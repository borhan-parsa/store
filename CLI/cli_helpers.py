# CLI/cli_helpers.py


class CLIHelpers:

    def get_input(self, prompt, value_type=str, required=True, min_value=None):
        while True:
            value = input(prompt).strip()

            if required and not value:
                print("This field is required.")
                continue

            if not value:
                return None

            try:
                value = value_type(value)
            except ValueError:
                print(
                    f"Invalid input. Please enter a valid "
                    f"{value_type.__name__}."
                )
                continue

            if min_value is not None and value < min_value:
                print(f"Value must be at least {min_value}.")
                continue

            return value

    def display_items(self, items):
        for item in items:
            item = dict(item)

            print(" | ".join(
                f"{key}: {value}"
                for key, value in item.items()
            ))

