"""Inheritance and method overriding for AI models."""
class AIModel:
    """Main class for AI models."""
    def __init__(self,model_name):
        self.model_name = model_name
        self.is_trained = False

    def train(self):
        """Train the model."""
        self.is_trained = True

    def describe(self):
        """Return model information."""
        return f"Model: {self.model_name}"

# ClassificationModel and RegressionModel are types of AIModel.
class ClassificationModel(AIModel):

    def __init__(self,model_name,classes):
        super().__init__(model_name)
        self.classes = classes

    def describe(self):
        """Return classification model information."""
        return f"{super().describe()} | Classes: {self.classes}"

class RegressionModel(AIModel):
    """Class for regression models."""

    def __init__(self,model_name,target_name):
        super().__init__(model_name)
        self.target_name = target_name

    def describe(self):
        """Return regression model information."""
        return f"{super().describe()} | Target: {self.target_name}"

def main():
    """Create, train, and display AI models."""
    clf = ClassificationModel("Random Forest",["Cat","Dog"])
    reg = RegressionModel("Linear Regression","House Price")

    # Train both models
    clf.train()
    reg.train()

    # Display model information
    print(f"{clf.describe()} | Trained: {clf.is_trained}")
    print(f"{reg.describe()} | Trained: {reg.is_trained}")


if __name__ == "__main__":
    main()
