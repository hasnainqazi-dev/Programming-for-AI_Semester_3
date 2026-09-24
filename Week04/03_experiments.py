import json
from pathlib import Path


class Experiment:
    def __init__(self,experiment_id,model_name,dataset_name,accuracy):
        if not 0 <= accuracy <= 1:
            raise ValueError("Accuracy must be between 0 and 1.")

        self.experiment_id = experiment_id
        self.model_name = model_name
        self.dataset_name = dataset_name
        self.accuracy = accuracy

    def to_dictionary(self):
        return {
            "experiment_id": self.experiment_id,
            "model_name": self.model_name,
            "dataset_name": self.dataset_name,
            "accuracy": self.accuracy,
        }


def save_experiments(experiments,file_path):
    """Save a list of experiments to a JSON file."""
    json_path = Path(file_path)

    # create the parent directory if it doesn't exist
    json_path.parent.mkdir(parents=True,exist_ok=True)

    experiment_records = []

    for experiment in experiments:
        experiment_records.append(experiment.to_dictionary())

    with json_path.open("w",encoding="utf-8") as file:
        json.dump(experiment_records,file,indent=4)


def load_experiments(file_path):
    """Load a list of experiments from a JSON file."""
    json_path = Path(file_path)

    if not json_path.exists():
        raise FileNotFoundError(f"No such file: '{json_path}'")

    with json_path.open("r",encoding="utf-8") as file:
        experiment_records = json.load(file)

    experiments = []

    for record in experiment_records:
        experiment = Experiment(record["experiment_id"],record["model_name"],record["dataset_name"],record["accuracy"])
        experiments.append(experiment)

    return experiments


def main():
    """Create, save, and compare AI experiments."""
    lab_folder = Path(__file__).resolve().parent
    json_path = lab_folder / "data" / "experiments.json"

    experiments = [
        Experiment("EXP-001","Logistic Regression","Student Performance",0.84),
        Experiment("EXP-002","Decision Tree","Student Performance",0.88),
        Experiment("EXP-003","k-Nearest Neighbors","Student Performance",0.91),
    ]

    save_experiments(experiments,json_path)
    print("Experiments saved at:",json_path.resolve())


if __name__ == "__main__":
    main()
