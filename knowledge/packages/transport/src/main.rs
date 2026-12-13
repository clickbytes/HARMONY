#![forbid(unsafe_code)]
use harmony_passive_interface::{Error, Marker, Profile, Request};

fn number(word: &str) -> Result<u16, Error> {
    let value = word.parse::<u16>().map_err(|_| Error::Endpoints)?;
    if word != value.to_string() {
        return Err(Error::Endpoints);
    }
    Ok(value)
}

fn execute(args: &[String]) -> Result<String, Error> {
    match args {
        [verb] if verb == "suite" => {
            let mut rows = Vec::new();
            for profile in [Profile::Slab, Profile::Compartment] {
                let levels = profile.parameters()?.levels;
                let tags: &[Marker] = match profile {
                    Profile::Slab => &[Marker::Absent],
                    Profile::Compartment => &[Marker::Left, Marker::Right],
                };
                for left in levels {
                    for right in levels {
                        for &marker in tags {
                            rows.push(Request::new(profile, left, right, marker)?.run()?);
                        }
                    }
                }
            }
            serde_json::to_string(&rows).map_err(|_| Error::Numerical)
        }
        [name, l, r, tag] => {
            let profile = match name.as_str() {
                "slab" => Profile::Slab,
                "compartment" => Profile::Compartment,
                _ => return Err(Error::Unsupported),
            };
            let marker = match tag.as_str() {
                "absent" => Marker::Absent,
                "left" => Marker::Left,
                "right" => Marker::Right,
                _ => return Err(Error::Marker),
            };
            let row = Request::new(profile, number(l)?, number(r)?, marker)?.run()?;
            serde_json::to_string(&row).map_err(|_| Error::Numerical)
        }
        _ => Err(Error::Unsupported),
    }
}
fn main() {
    let result = std::env::args_os()
        .skip(1)
        .map(|s| s.into_string().map_err(|_| Error::Unsupported))
        .collect::<Result<Vec<_>, _>>()
        .and_then(|args| execute(&args));
    match result {
        Ok(data) => println!("{data}"),
        Err(e) => {
            eprintln!("Interface refused ({e:?})");
            std::process::exit(2);
        }
    }
}
