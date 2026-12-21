# Django Jumpstart<br>A Foundational Django Setup For Simple Startup and Development

## Purpose
Django Jumpstart is a project meant to save time in building and maintaining a Django/Postgres backend using a container-based environment. A working knowledge of Python, Django, Postgres, and Docker is still needed to this setup, though.

This repo is always a work in progress. Use this code at your own risk. There are many more processes and code simplification techniques that will be standardized by this project over time. Note that this project is versioned and will be tagged in the `__version__.py` file and Github to make compatibility management easier.

---

## Features
- Prebuilt settings files for development and production
- A scalable and commonly recognizable file structure
- Automatic import of Models, Views, etc
- Project metadata, dependencies, and pytest configuration managed in `pyproject.toml`
- Makefile automation for one-command new project setup
- Dockerfile and docker-compose ready to go
- Django-extensions and iPython for advanced shell interaction
- Shortcuts for common commands:
    - `manage` or `m` = `python manage.py`
    - `shell_plus` or `sp` = `python manage.py shell_plus`

---

## Setup
This setup prefers a development environment using either pure Linux or WSL/WSL2. Note, WSL2 has a few issues in Windows 10, so if you are using Windows 10, consider using WSL. Otherwise Windows 11 WSL2 work like a treat.

The containerization tool used in these instructions is Docker but any other container service, like podman, should work, but its up to you to know the syntax differences.

The IDE instructions are based on VSCode. Even if your development setup is different, these instructions should likely work with just a little change in how you might execute each part.

### Python Versions & Dependencies:
This project and the Docker setup are currently built with Python 3.15.3. Project metadata, dependencies, and pytest settings are managed in `pyproject.toml`.

- **Production dependencies** live under `[project].dependencies` in `pyproject.toml` and are installed in `Dockerfile` via `pip install .`.
- **Development dependencies** (such as `ipython` and `pytest-django`) live under `[project.optional-dependencies]` (`dev`) and are installed in `Dockerfile.dev` via `pip install -e ".[dev]"`.

Docker takes care of installing dependencies inside the containers, so a local virtual environment is optional. However, if you want local IDE support (e.g., linting, autocomplete, or running commands locally), you can set up a local virtual environment (such as with `pyenv`) and install from `pyproject.toml` as shown below.


### Automatic Setup (Recommended)
After creating and cloning your new repo (see Step 1 below), you can run the full setup automatically with `make`:
```
make setup
```
Or pass your lowercase `snake_case` project and app names upfront to skip the naming prompts:
```
make setup PROJECT=my_project APP=my_app
```

`make setup` automatically handles all of the setup steps:
1. Prompts for (or uses) your project and app names, replaces all `project_name`/`PROJECT_NAME`/`ProjectName` and `app_name`/`APP_NAME`/`AppName` references across the project (including `pyproject.toml`), and renames the `project_name/`, `app_name/`, and `tests/tests_app_name/` directories.
2. Generates a `.env` file with a random Django `SECRET_KEY`.
3. If you have an active local virtual environment (e.g. `pyenv` or `venv`), installs the project and dev dependencies locally via `pip install -e ".[dev]"` (pass `SKIP_LOCAL_INSTALL=1` to skip).
4. Builds and starts the Docker development containers (`docker compose up -d --build --force-recreate`).
5. Waits for Postgres to be ready, runs `python manage.py migrate`, and prompts you to create a superuser account.

If you only want to rename the project/app and generate `.env` before customizing models or starting Docker, run:
```
make init
```
Run `make help` to see all available commands. After setup, review `pyproject.toml` to update fields like `description`, `version`, and any extra dependencies your project needs.

---

### Manual Setup

**1. Create a new repo**
You can template Django Jumpstart to create a new repository. I recommend this method. After you do so, just `git clone` the new repo and follow the next instructions. If you have a repo, and you want to setup Django for the first time using this repo, you can `git clone` the Django Jumpstart repo directly into the existing repo:
```
cd /path/to/repos/project_directory
git clone git@github.com:manningmattw/django-jumpstart.git .
```
Then, just follow the next instructions.


**2. Update project name and app name and all references**

I load open VSCode from the project directory with `code .` since I am using WSL 2. This opens VSCode to work with the WSL instance directly.

- In VSCode, Edit > Replace in Files:
    - from `project_name` to your_lowercase_project_name
    - from `PROJECT_NAME` to YOUR_UPPERCASE_PROJECT_NAME
    - from `ProjectName` to YourCamelCaseProjectName
    - from `app_name` to your_lowercase_app_name
    - from `APP_NAME` to YOUR_UPPERCASE_APP_NAME
    - from `AppName` to YourCamelCaseAppName

This will also update the package name, package discovery, and pytest settings in `pyproject.toml`. Review `pyproject.toml` to update fields like `description`, `version`, and any additional dependencies your project needs.


**3. (Optional) Set up a local virtual environment with `pyproject.toml`**

If you want a local Python environment for IDE support or running tools outside Docker, create and activate a virtual environment with Python 3.15.3 (for example, using `pyenv` or `python -m venv`), then install the project and development dependencies in editable mode:
```
pip install -e ".[dev]"
```


**4. Create a .env file with a generated SECRET_KEY for Django in it**

Run the following command:
```
python django_jumpstart.py
```
This will create a `.env` file and add `SECRET_KEY=<random secret key>` to the `.env` file. This also outputs the version of Django Jumpstart used to build this project.


**5. Build the development containers**

I use Windows Terminal, which supports tabs, so I dedicate a tab to the container, because it let's me watch the Django manage console output, which is useful in debugging and testing. So, in a new terminal tab/window, navigate to /path/to/repos/project_directory/ and run
```
docker compose up --build --force-recreate
```

The development container installs dependencies from `pyproject.toml` (`pip install -e ".[dev]"`). Whenever you add or update dependencies in `pyproject.toml`, rebuild the container with `docker compose up --build`.

If the postgres fails when running, and Django manage doesn't start, `CTRL-C` and `docker compose up` again and it should work. Once the services are up, navigate to http://localhost:8000 and you should see a hello world index view. This will prove that the setup is working.


**6. Migrate the built-in Django modules and create the superuser account.**

There is an example model built, and if you want to use it, you will need to make a migration first. Otherwise, I recommend replacing the example code with your own before doing any migration file creation. Therefore, we need a new terminal window in the /path/to/repos/project_directory location. Then, exec into an interactive app container instance:
```
docker compose exec -it app bash
```
Now, migrate the current migrations from the built-in Django modules, using the `manage` alias:
```
manage migrate
```
Then, you will need to create a superuser account:
```
manage createsuperuser
```
Then, navigate in your browser to http://localhost:8000/admin, and use your new superuser account to log in.

---

## Good to Know Things
### Django Shell Plus
One of the most powerful ORM testing tools is the Django shell. In the exec web shell, you can use the aliases `sp` or `shell_plus` to access it. In the settings files, there is a `SHELL_PLUS_IMPORTS` list where you can add custom imports for shell_plus.

### Django Management Commands
`m` or `manage` without anything else will give a full list of the management commands, including any custom management commands you make. There is an example management command in the app management/commands directory, if you need an example of a command.

### Quick commands
List available `Makefile` commands:
```
make help
```

Build and spin up the Docker image and console (`make up` runs detached, `make logs` tails output):
```
docker compose up --build
```

After pressing `CTRL-C` in the Docker console, you should down the image to shutdown the network, too (`make down`):
```
docker compose down
```

Load the exec shell for the app container (`make shell`):
```
docker compose exec -it app bash
```

Load the exec shell for the postgres container (`make db-shell`):
```
docker compose exec -it db bash
```
