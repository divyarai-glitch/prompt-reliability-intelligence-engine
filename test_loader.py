from prompt_engine.config_loader import load_experiment


experiment = load_experiment(
    "examples/refund_experiment.yaml"
)

print("Experiment loaded successfully!")

print(
    "Experiment ID:",
    experiment["experiment"]["experiment_id"]
)

print(
    "Suite:",
    experiment["suite"]["suite_id"]
)

print(
    "Policy:",
    experiment["policy"]["policy_id"]
)

print(
    "Policy version:",
    experiment["policy"]["version"]
)

print(
    "Number of scenarios:",
    len(experiment["suite"]["scenarios"])
)