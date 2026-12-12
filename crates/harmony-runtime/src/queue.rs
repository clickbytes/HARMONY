use crate::{Clock, Program};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

#[derive(Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Initial {
    capacity: u8,
    occupancy: u8,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub(crate) enum Action {
    Arrive,
    Depart,
}

#[derive(Clone, Copy, Default, Serialize)]
struct State {
    occupancy: u8,
    arrivals: u16,
    rejected: u16,
    departures: u16,
}

impl State {
    fn transition(&mut self, action: Action) -> Result<&'static str, &'static str> {
        let outcome = match action {
            Action::Arrive => {
                self.arrivals += 1;
                if self.occupancy == 0 {
                    self.occupancy = 1;
                    "admitted"
                } else {
                    self.rejected += 1;
                    "rejected"
                }
            }
            Action::Depart if self.occupancy == 1 => {
                self.occupancy = 0;
                self.departures += 1;
                "departed"
            }
            Action::Depart => return Err("departure from empty queue"),
        };
        if self.arrivals != self.departures + self.rejected + u16::from(self.occupancy) {
            return Err("queue balance failed");
        }
        Ok(outcome)
    }
}

pub(crate) fn execute(p: Program<Initial, Action>) -> Result<Value, &'static str> {
    if p.initial.capacity != 1 || p.initial.occupancy != 0 {
        return Err("expected empty capacity-one queue");
    }
    let mut clock = Clock::new(&p);
    let mut state = State::default();
    let mut events = Vec::new();
    let mut samples = Vec::new();
    let sample = |at_ms: u32, s: State| json!({"at_ms":at_ms,"state":s});
    for e in p.events {
        samples.extend(clock.before(e.at_ms).map(|t| sample(t, state)));
        let before = state;
        let outcome = state.transition(e.action)?;
        events.push(
            json!({"at_ms":e.at_ms,"priority":e.priority,"action":e.action,
                           "before":before,"after":state,"outcome":outcome}),
        );
    }
    samples.extend(clock.before(p.horizon_ms + 1).map(|t| sample(t, state)));
    Ok(json!({"events":events,"samples":samples,"final":state,"termination":"horizon"}))
}
