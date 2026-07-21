def add_tex_command(command: str, *args: str) -> str:
    command_str = f"\\{command}"
    args_str = ""
    for arg in args:
        args_str += f"{{{arg}}}"
    return f"{command_str}{args_str}"


def add_to(tex: str, command: str, *args: str) -> str:
    return tex + add_tex_command(command, *args) + "\n"


def create_section(name: str, tex: str) -> str:
    match name.lower():
        case "skills":
            tex = add_to(tex, "insertskills")
    return add_tex_command("resumesection", name, tex)
