# app.py

from CLI.product_cli import ProductCLI
from CLI.category_cli import CategoryCLI


def get_commands(cli):
    commands = {}

    for method_name in dir(cli):
        method = getattr(cli, method_name)

        if hasattr(method, "menu_name"):
            commands[method.menu_name] = method

    return commands

def main():
    product_cli = ProductCLI()
    category_cli = CategoryCLI()

    commands = {
        **get_commands(product_cli),
        **get_commands(category_cli),}
    
    while True:  
        for index, command_name in enumerate(commands, start=1):
            print(f"{index}. {command_name}")
        print("0. Exit")

        choice = input("Select an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        command_names = list(commands.keys())

        try:
            choice = int(choice)
            if choice < 1:
                raise ValueError
            command_name = command_names[choice - 1]
            commands[command_name]()
        except (ValueError, IndexError):
            print("Invalid option. Please try again.")
            continue

if __name__ == "__main__":
    main()
    
# python -m app

