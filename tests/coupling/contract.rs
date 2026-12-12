use harmony_coupling::*;

fn plan(case: Case, scheme: Scheme, hz: u32) -> Plan {
    Plan {
        case,
        scheme,
        windows_per_second: hz,
        local: [2, 4],
    }
}

#[test]
fn unsupported_clocks() {
    for hz in [0, 3, 7, 129, 256, u32::MAX] {
        assert_eq!(
            plan(Case::Pair, Scheme::Explicit, hz).start(),
            Err(Error::Clock)
        );
    }
    for local in [[0, 0], [1, 8], [4, 4], [2, 3], [16, 8]] {
        assert_eq!(
            Plan {
                local,
                ..plan(Case::Ramp, Scheme::Implicit, 4)
            }
            .start(),
            Err(Error::Clock)
        );
    }
    for n in [0, 3, 16, u32::MAX] {
        assert_eq!(local_probe(n), Err(Error::Clock));
    }
}

#[test]
fn exact_retry_after_negative_stock() {
    for scheme in [Scheme::Explicit, Scheme::Implicit] {
        let mut sim = plan(Case::Stiff, scheme, 1).start().unwrap();
        let initial = serde_json::to_vec(&sim).unwrap();
        let failed = sim.advance().unwrap_err();
        assert_eq!(failed.error, Error::InvalidStock);
        assert!(failed.work.left_steps > 0);
        assert_eq!(sim.advance(), Err(failed));
        assert_eq!(serde_json::to_vec(&sim).unwrap(), initial);
        let report = sim.run();
        assert_eq!(report.start, report.committed);
        assert_eq!(report.failure, Some(failed));
    }
}

#[test]
fn exact_checkpoint_replay_across_event() {
    for scheme in [Scheme::Explicit, Scheme::Implicit] {
        for hz in FREQUENCIES {
            for local in LOCAL_COUNTS {
                let mut sim = Plan {
                    local,
                    ..plan(Case::Switch, scheme, hz)
                }
                .start()
                .unwrap();
                while sim.frame().tick < 7 * TICKS_PER_S {
                    sim.advance().unwrap();
                }
                let checkpoint = sim;
                let mut frames = vec![];
                let mut jumps = 0;
                let mut reverse = false;
                while let Some(step) = sim.advance().unwrap() {
                    if let Some(mut before) = step.before_switch {
                        jumps += 1;
                        assert_eq!(before.tick, SWITCH_TICK);
                        assert!(!before.switched);
                        before.switched = true;
                        assert_eq!(before, step.frame);
                    }
                    if step.frame.tick > SWITCH_TICK && step.signed_transfer_mol < 0. {
                        reverse = true;
                    }
                    frames.push(step);
                }
                assert_eq!(jumps, 1);
                assert!(reverse);
                let mut restored = checkpoint;
                let mut replay = vec![];
                while let Some(step) = restored.advance().unwrap() {
                    replay.push(step);
                }
                assert_eq!(
                    serde_json::to_vec(&frames).unwrap(),
                    serde_json::to_vec(&replay).unwrap()
                );
                assert_eq!(
                    serde_json::to_vec(&sim).unwrap(),
                    serde_json::to_vec(&restored).unwrap()
                );
                assert_eq!(restored.advance(), Ok(None));
                assert_eq!(sim, restored);
            }
        }
    }
}

#[test]
fn implicit_counts_every_trial() {
    let mut sim = plan(Case::Ramp, Scheme::Implicit, 1).start().unwrap();
    let step = sim.advance().unwrap().unwrap();
    assert!(step.work.trials > 1 && step.work.trials <= MAX_TRIALS);
    assert_eq!(step.work.ab_evaluations, 1 + step.work.trials);
    assert_eq!(step.work.left_steps, 2 * step.work.trials);
    assert_eq!(step.work.right_steps, 4 * step.work.trials);
    assert_eq!(step.work.bc_evaluations, 8 * step.work.trials);
    assert_eq!(step.work.reconciliations, step.work.trials);
    assert!(step.residual_mol.unwrap() <= INTERFACE_TOL_MOL);
    assert_eq!(sim.work(), step.work);
    let mut explicit = plan(Case::Ramp, Scheme::Explicit, 1).start().unwrap();
    let step = explicit.advance().unwrap().unwrap();
    assert_eq!(step.work.trials, 1);
    assert_eq!(step.residual_mol, None);
}
