# Sonar-API

A modern, high-performance REST API backend for the Sonar App, built with Python 3.13.x, FastAPI, and MongoDB. This repository provides a comprehensive set of endpoints for managing users, events, subevents, volunteer tasks, check-ins, notifications, scoring, and support messaging.

## Features

- **Fast & Modern**: Built with FastAPI for high performance and automatic API documentation
- **Async MongoDB**: Uses Motor for async database operations
- **Comprehensive API**: Includes endpoints for authentication, events, volunteers, notifications, and more
- **Auto Documentation**: Interactive API docs available at `/docs` (Swagger UI).
- **Type Safety**: Full Pydantic validation for request/response models
- **Testing**: Includes pytest suite with async support

## Prerequisites

Before installing, ensure you have the following:

**Devcontainer Setup**
- WSL or Docker Desktop
- VSCode
- Git

**Local Setup**
- Python 3.13.x or higher
- pip (Python package installer)
- MongoDB instance (local or remote)
- Git

## Devcontainer Setup (Recommended)

This project includes a devcontainer configuration for a consistent development environment.

**What are Containers?**
Containers package applications and their dependencies into isolated environments that run in userspace on the host operating system's kernel. Unlike virtual machines (VMs) which emulate entire hardware systems including CPU, memory, and storage, containers share the host's kernel and only isolate the application processes. This makes containers lightweight, fast to start, and efficient with system resources.

**What are Devcontainers?**
Development Containers (devcontainers) are containers specifically configured for development purposes. While regular containers are typically optimized for running applications in production, devcontainers are designed to provide a complete development environment with:
- Pre-installed development tools and dependencies
- Editor configurations and extensions
- Debug capabilities
- Volume mounts for live code editing

### Installing and Running Devcontainer:

#### WSL / Linux

The recommended way of installing all the prerequisites for devcontainers is Docker CLI through WSL (Windows Subsystem for Linux) instead of Docker Desktop. For Linux instructions, you can pretty much copy all the Linux commands. Using WSL instead of Docker Desktop is recommended because of performance gains. I've personally seen build times on huge repos go from 15 minutes to 5 minutes.

**Pre-reqs**

The devcontainer uses Starship for a better shell prompt that provides you with more information. It requires a Nerd Font to use. In PowerShell type:

```powershell
winget install JetBrainsMono.NerdFont
```

Then inside VSCode, open Settings → `Terminal > Integrated: Font Family` → set to `JetBrainsMono Nerd Font`

**1. Install WSL and Ubuntu**

The first step is installing WSL on your system and a Linux distro. The distro doesn't matter - if you want to save space or are more comfortable using a different distro, just use the appropriate commands for that distro. For simplicity and support, we'll be using Ubuntu.

In PowerShell, type:
```powershell
wsl --install
# YOU MUST RESTART YOUR PC BEFORE CONTINUING
wsl --install -d Ubuntu
```

After installing Ubuntu, you will be prompted to create a username and password for your Ubuntu system - **remember this password**. Once finished, you will be inside Ubuntu. If you ever need to get back later, just type `wsl` in PowerShell again.

**2. Install and Configure Docker**

Once inside Ubuntu, we want to download and configure Docker. If you're on Windows 11 or using a native installation of Linux, you may follow these commands to install the latest version of docker:

```bash
sudo apt update && sudo apt upgrade

# Update package index and install prerequisites
sudo apt update
sudo apt install ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Set up the Docker repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Verify installation
sudo docker --version
```

Then on Windows 11 and Linux we want to make sure the service will start automatically:

```bash
sudo systemctl enable --now docker
sudo service docker start
```

Lastly, we want to ensure Docker can run without sudo permissions:

```bash
sudo usermod -aG docker $USER
```

**3. Configure VSCode**

1. Configure the terminal to use JetBrainsMono Nerd Font if you haven't already: Settings → `Terminal > Integrated: Font Family` → set to `JetBrainsMono Nerd Font`
2. **IMPORTANT**: For this to work, your code must live inside WSL. In WSL, create a folder for your projects (e.g., `mkdir ~/Repos`). Then:
    - In VSCode, press `Ctrl+Shift+P` and select `WSL: Connect to WSL`
    - Clone your repo inside the Repos folder, or navigate to an existing project folder
3. Once connected to WSL, you should be prompted to install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
4. When prompted, click "Reopen in Container" (or use Command Palette `Ctrl+Shift+P`: `Dev Containers: Reopen in Container`)

#### macOS (& Windows Docker Desktop)

For macOS users, Docker Desktop is the recommended approach. Windows users who prefer not to use WSL can also follow this guide, though WSL offers better performance.

**Pre-reqs**

The devcontainer uses Starship for a better shell prompt that provides more information. It requires a Nerd Font to use.

On macOS, install using Homebrew:
```bash
brew tap homebrew/cask-fonts
brew install --cask font-jetbrains-mono-nerd-font
```

On Windows, use PowerShell:
```powershell
winget install JetBrainsMono.NerdFont
```

If you do not have Homebrew installed, you can go to the [Nerd Font Website](https://www.nerdfonts.com/font-downloads) and manually install one of your choice.

Then in VSCode: `Settings → Terminal > Integrated: Font Family` → set to `JetBrainsMono Nerd Font` or your nerd font of choice.

**1. Install Docker Desktop**

Download and install Docker Desktop:
- **macOS**: Download from [Docker Desktop](https://www.docker.com/products/docker-desktop)
  - For Apple Silicon (M1/M2/M3): Download the ARM64 version
  - For Intel Macs: Download the AMD64 version
- **Windows**: Download from [Docker Desktop](https://www.docker.com/products/docker-desktop) for Windows.

After installation:
1. Launch Docker Desktop
2. Sign in with your Docker account (create one if needed)
3. Wait for Docker to start (whale icon in system tray/menu bar should appear)

**2. Verify Docker Installation**

Open Terminal (macOS) or PowerShell (Windows) and run:
```bash
docker --version
docker ps
```

Both commands should execute without errors.

**3. Configure VSCode**

1. Install [Visual Studio Code](https://code.visualstudio.com/) if you haven't already
2. Clone or open this repository in VSCode
3. Install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
4. When prompted, click "Reopen in Container" (or use Command Palette: `Dev Containers: Reopen in Container`)

The devcontainer will automatically:
- Set up Python 3.13.x
- Install all dependencies from requirements.txt
- Configure the development environment
- Mount your code for live editing

This ensures all developers work in an identical environment, eliminating "works on my machine" issues.

## Manual Installation (Not Recommended)

After installing the previously mentioined tools (Git, Python, etc):

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Sonar-API
```

Or through VSCode select `Git: clone respository`.

### 2. Create a Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Post-Installation

### Configure Environment Variables

Create a `.env` file in the project root directory with the following variables:

```env
MONGO_URI=mongodb://{url}
API_URL=127.0.0.1:8000
DB_NAME={sonar_db}
```

Update the values according to your MongoDB setup:
- `MONGO_URI`: Your MongoDB connection string
- `DB_NAME`: The name of your database
- `API_URL`: For production use to allow cors. Set this to local host in your dev environment.

### Run the Application

Start the development server using uvicorn:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

For production, run without the `--reload` flag:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 6. Access API Documentation

Once the server is running, you can access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs

## Running Tests

Execute the test suite using pytest:

```bash
pytest
```

For verbose output:

```bash
pytest -v
```

## Project Structure

```
Sonar-API/
├── .devcontainer/   # Configuration files for devcontainer.
├── config/          # Configuration and database setup
├── data/            # Data models and schemas
├── enums/           # Enumeration types
├── repositories/    # Database access layer
├── routes/          # API route handlers
├── services/        # Business logic layer
├── scripts/         # Utility scripts
├── tests/           # Test suite
├── utils/           # Helper utilities
├── main.py          # Application entry point
└── requirements.txt # Python dependencies
```

## API Endpoints

The API includes the following main routes:

- `/users` - User management
- `/events` - Event operations
- `/subevents` - Subevent management
- `/scores` - Scoring system
- `/volunteer-tasks` - Volunteer task management
- `/volunteer-task-assignments` - Task assignments
- `/checkins` - Check-in operations
- `/support-messages` - Support messaging
- `/notifications` - Notification system
- `/auth` - Authentication endpoints

## Docker Support

This project includes a production-ready Dockerfile for containerized deployment. The container is automatically built and deployed through GitHub Actions CI/CD pipeline to Azure Web App.

### Container Image

The Dockerfile creates a lightweight Python 3.13 container with:
- FastAPI application and all dependencies
- Uvicorn server configured for production
- Exposed port 8000 for HTTP traffic
- Health check endpoint monitoring
- Optimized layer caching for faster builds

### Automated Deployment

The project uses GitHub Actions to automatically:
1. Build the Docker image on push to main branch
2. Push the image to Azure Container Registry
3. Deploy to Azure Web App for Containers
4. Perform health checks to verify deployment

### Manual Docker Operations

While automated deployment is recommended, you can build and run the container locally for testing:

**Build the image:**

**Reminder**: remove the `.env` file before building.
```bash
docker build -t sonar-api:local .
```

**Run the container:**
```bash
docker run -d \
  -p 8000:8000 \
  -e MONGO_URI=your_mongodb_uri \
  -e DB_NAME=your_database_name \
  --name sonar-api \
  sonar-api:local
```
**NOTE**: remove the `.env` files before building. Python-dotenv will prefer using existing variables anyway.

**View logs:**
```bash
docker logs -f sonar-api
```

**Stop the container:**
```bash
docker stop sonar-api
docker rm sonar-api
```

### Environment Variables for Docker

When running the container, ensure these environment variables are set:
- `MONGO_URI` - MongoDB connection string
- `DB_NAME` - Database name
- `API_URL` - Internal frontend url for cors configuration
- `PORT` (optional) - Server port (defaults to 8000)

For production deployments, these are configured in Azure Web App settings.