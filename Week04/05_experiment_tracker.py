import json
from pathlib import Path

from experiment import Experiment


def add_experiment(experiments, experiment_id, model_name, dataset_name, accuracy):
    """Create, Validate, and add an experiment."""
    try:
        accuracy = float(accuracy)
    except ValueError:
        raise ValueError("Accuracy must be a number.")

    experiment = Experiment(experiment_id,model_name,dataset_name,accuracy)
    experiments.append(experiment)
    return experiment

def display_experiments(experiments):
    """Display all experiments clearly."""
    if not experiments:
        print("No experiments are available")
        return

    for experiment in experiments:
        print(f"{experiment.experiment_id} | {experiment.model_name} | {experiment.dataset_name} | Accuracy: {experiment.accuracy:.2f}")

def search_experiment(experiments, experiment_id):
    """Return an experiment with the given ID."""
    for experiment in experiments:
        if experiment.experiment_id == experiment_id:
            return experiment

    return None

def find_best_experiment(experiments):
    """Return the experiment with the highest accuracy."""
    if not experiments:
        return None

    return max(experiments,key=lambda experiment: experiment.accuracy)
    # key tells python which value should be used to compare the items

def save_experiments(experiments, file_path):
    """Save a list of experiments to a JSON file."""
    json_path = Path(file_path)
    json_path.parent.mkdir(parents=True,exist_ok=True)

    records = [experiment.to_dictionary() for experiment in experiments]

    with json_path.open("w",encoding="utf-8") as file:
        json.dump(records,file,indent=4)

def load_experiments(file_path):
    """Load experiments from JSON."""
    json_path = Path(file_path)

    if not json_path.exists():
        return []
    try:
        with json_path.open("r",encoding="utf-8") as file:
            records = json.load(file)

    except json.JSONDecodeError:
        print("The Experiment JSON data is invalid.")
        return []

    experiments = []

    for record in records:
        experiment = Experiment(record["experiment_id"],record["model_name"],record["dataset_name"],record["accuracy"])
        experiments.append(experiment)

    return experiments

def write_summary(experiments, file_path):
    """Write a text summary of all experiments."""
    report_path = Path(file_path)
    report_path.parent.mkdir(parents=True,exist_ok=True)

    best = find_best_experiment(experiments)

    lines = ["Experiment Summary"]
    for experiment in experiments:
        lines.append(f"{experiment.experiment_id} | {experiment.model_name} | Accuracy: {experiment.accuracy:.2f}")

    if best is not None:
        lines.append("")
        lines.append("Best Experiment")
        lines.append(f"{best.experiment_id} | {best.model_name} | Accuracy: {best.accuracy:.2f}")

    with report_path.open("w",encoding="utf-8") as file:
        file.write("\n".join(lines))

def run_assertions():
    """Run basic tests for the experiment tracker."""
    experiments = []

    experiment1 = add_experiment(experiments,"EXP-001","Logistic Regression","Student Performance","0.84")
    experiment2 = add_experiment(experiments,"EXP-002","Decision Tree","Student Performance",0.88)
    experiment3 = add_experiment(experiments,"EXP-003","kNN","Student Performance",0.91)

    assert experiment1.accuracy == 0.84

    assert experiment1.to_dictionary() == {
        "experiment_id": "EXP-001",
        "model_name": "Logistic Regression",
        "dataset_name": "Student Performance",
        "accuracy": 0.84,
    }

    assert search_experiment(experiments,"EXP-002") == experiment2
    assert search_experiment(experiments,"EXP-999") is None
    assert find_best_experiment(experiments) == experiment3

    try:
        add_experiment(experiments,"EXP-004","Random Forest","Student Performance",1.5)
        assert False

    except ValueError:
        pass

def main():
    """Run the complete experiment tracker."""
    lab_folder = Path(__file__).resolve().parent
    json_path = lab_folder / "data" / "experiments.json"
    report_path = lab_folder / "reports" / "experiment_summary.txt"

    run_assertions()

    experiments = load_experiments(json_path)

    print(f"Loaded {len(experiments)} experiment(s) at startup.")

    if not experiments:
        add_experiment(experiments,"EXP-001","Logistic Regression","Student Performance",0.84)
        add_experiment(experiments,"EXP-002","Decision Tree","Student Performance",0.88)
        add_experiment(experiments,"EXP-003","kNN","Student Performance",0.91)

    print("\nAll Experiments")
    display_experiments(experiments)

    print("\nSearch Result")

    found = search_experiment(experiments,"EXP-002")

    if found is not None:
        print(found.to_dictionary())
    else:
        print("Experiment was not found.")

    print("\nBest Experiment")

    best = find_best_experiment(experiments)

    if best is not None:
        print(f"{best.experiment_id} | {best.model_name} | Accuracy: {best.accuracy:.2f}")

    save_experiments(experiments,json_path)

    write_summary(experiments,report_path)

    reloaded_experiments = load_experiments(json_path)

    print(f"\nSuccessfully reloaded {len(reloaded_experiments)} experiment(s).")

    assert len(reloaded_experiments) == len(experiments)


if __name__ == "__main__":
    main()
