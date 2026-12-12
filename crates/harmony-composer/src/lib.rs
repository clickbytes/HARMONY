//! Compile trusted pair interactions before evaluating any physical law.
#![forbid(unsafe_code)]

mod evolution;
pub use harmony_interactions::*;

/// Positive input magnitudes smaller than this limit are outside this profile.
pub const MIN_INPUT: f64 = 1.0 / 1_048_576.0;
pub const BALANCE_LIMIT: f64 = 2e-12;

#[derive(Clone, Debug)]
pub struct Request<'a> {
    pub initial: State,
    pub ports: [Port; 2],
    pub bindings: Vec<Binding<'a>>,
    pub claims: Vec<Claim>,
}

impl<'a> Request<'a> {
    /// Explicit fixture convention. No law is added to the supplied list.
    pub fn laboratory(initial: State, duration_s: f64, bindings: Vec<Binding<'a>>) -> Self {
        let ports = [Side::A, Side::B].map(|side| Port {
            side,
            unit: initial.unit,
            frame: Frame::Laboratory,
            interval: Interval {
                start_s: 0.,
                duration_s,
            },
        });
        let mut claims = Vec::new();
        for side in [Side::A, Side::B] {
            for resource in [Resource::State(side), Resource::Reservoir(side)] {
                claims.push(Claim {
                    resource,
                    owner: Owner::Store(side),
                });
            }
        }
        for binding in &bindings {
            let flux = binding.parameters.flux();
            claims.push(Claim {
                resource: Resource::Flux(flux),
                owner: Owner::Process(flux),
            });
        }
        Self {
            initial,
            ports,
            bindings,
            claims,
        }
    }
}

/// A checked, immutable plan. No file names, code or unchecked callback from the caller.
#[derive(Clone, Debug)]
pub struct Plan {
    initial: State,
    ports: [Port; 2],
    exchange: Option<Parameters>,
    meter: Option<Parameters>,
    claims: Vec<Claim>,
}

impl Plan {
    pub fn initial(&self) -> State {
        self.initial
    }
    pub fn ports(&self) -> &[Port; 2] {
        &self.ports
    }
    pub fn claims(&self) -> &[Claim] {
        &self.claims
    }
    pub fn laws(&self) -> impl Iterator<Item = Parameters> {
        [self.exchange, self.meter].into_iter().flatten()
    }
}

fn bounded(value: f64, upper: f64) -> bool {
    value == 0. || (MIN_INPUT..=upper).contains(&value)
}

pub fn compile(request: &Request<'_>) -> Result<Plan, Error> {
    let Request {
        initial,
        ports,
        bindings,
        claims,
    } = request;
    if ports[0].side != Side::A || ports[1].side != Side::B {
        return Err(Error::Orientation);
    }
    let clock = ports[0].interval;
    for port in ports {
        if port.unit != initial.unit {
            return Err(Error::Unit);
        }
        if port.frame != Frame::Laboratory {
            return Err(Error::Frame);
        }
        if port.interval != clock || clock.start_s != 0. || !bounded(clock.duration_s, 30.) {
            return Err(Error::Time);
        }
    }
    if !initial.stocks.iter().all(|&x| bounded(x, 32.)) {
        return Err(Error::Domain);
    }
    if bindings.is_empty() {
        return Err(Error::MissingLaw);
    }
    let mut exchange = None;
    let mut meter = None;
    for binding in bindings {
        if binding.id != binding.parameters.flux().id() {
            return Err(Error::UnknownLaw);
        }
        let slot = match binding.parameters {
            Parameters::Exchange {
                forward_per_s,
                reverse_per_s,
            } => {
                if !bounded(forward_per_s, 1.) || !bounded(reverse_per_s, 1.) {
                    return Err(Error::Domain);
                }
                &mut exchange
            }
            Parameters::Meter { mol_per_s } => {
                if initial.unit != Unit::Moles {
                    return Err(Error::Unit);
                }
                if !bounded(mol_per_s.abs(), 1.) {
                    return Err(Error::Domain);
                }
                &mut meter
            }
        };
        if slot.replace(binding.parameters).is_some() {
            return Err(Error::DuplicateLaw);
        }
    }
    // Only the two stores and the explicitly selected processes can own resources.
    let mut owned = Vec::new();
    for claim in claims {
        let expected = match claim.resource {
            Resource::State(side) | Resource::Reservoir(side) => Owner::Store(side),
            Resource::Flux(Flux::Exchange) if exchange.is_some() => Owner::Process(Flux::Exchange),
            Resource::Flux(Flux::Meter) if meter.is_some() => Owner::Process(Flux::Meter),
            Resource::Flux(_) => return Err(Error::Ownership),
            Resource::Event | Resource::Field => return Err(Error::UnsupportedResource),
        };
        if claim.owner != expected || owned.contains(&claim.resource) {
            return Err(Error::Ownership);
        }
        owned.push(claim.resource);
    }
    // Uniqueness and the closed resource set make this a completeness check.
    if owned.len() != 4 + bindings.len() {
        return Err(Error::Ownership);
    }
    Ok(Plan {
        initial: *initial,
        ports: *ports,
        exchange,
        meter,
        claims: claims.clone(),
    })
}
