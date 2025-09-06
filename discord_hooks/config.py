import yaml
import sys


def load_config(file_path):
    """Load and parse the YAML file from the given path."""
    try:
        with open(file_path, "r") as file:
            data = yaml.safe_load(file)
            return data
    except FileNotFoundError:
        print(f"Error: The file at path '{file_path}' does not exist.")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error: Failed to parse YAML. {e}")
        sys.exit(1)
