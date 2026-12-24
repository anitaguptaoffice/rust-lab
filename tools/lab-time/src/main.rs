use std::{
    env,
    ffi::OsString,
    process::{Command, ExitCode},
    time::{Duration, Instant},
};

fn median(samples: &mut [Duration]) -> Duration {
    samples.sort_unstable();
    let upper = samples.len() / 2;
    let lower = (samples.len() - 1) / 2;
    samples[lower] + (samples[upper] - samples[lower]) / 2
}

fn run(args: Vec<OsString>) -> Result<(), String> {
    let (program, rest) = args
        .split_first()
        .ok_or("usage: lab-time COMMAND [ARG ...]")?;
    let mut command = Command::new(program);
    command.args(rest);
    let mut samples = [Duration::ZERO; 5];
    for sample in &mut samples {
        let start = Instant::now();
        let status = command.status().map_err(|e| e.to_string())?;
        *sample = start.elapsed();
        if !status.success() {
            return Err(format!("command failed with {status}"));
        }
    }
    let mid = median(&mut samples);
    eprintln!(
        "runs={} min={:?} median={mid:?} max={:?}",
        samples.len(),
        samples[0],
        samples.last().unwrap()
    );
    Ok(())
}

fn main() -> ExitCode {
    match run(env::args_os().skip(1).collect()) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("lab-time: {error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn unsorted_samples() {
        assert_eq!(
            median(&mut [9, 2, 7, 2, 8].map(Duration::from_secs)),
            Duration::from_secs(7)
        );
    }

    #[test]
    fn missing_command() {
        assert!(run(vec![]).is_err());
    }
}
