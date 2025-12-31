# Deployment Guide for RightsKeeper

This guide provides the necessary steps to deploy the RightsKeeper application to a Linux VPS (Ubuntu).

## 1. Install Docker on Ubuntu

Run the following commands to install Docker and Docker Compose on your Ubuntu VPS:

```bash
# Update package index
sudo apt-get update

# Install prerequisite packages
sudo apt-get install -y ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# (Optional) Verify that the Docker Engine installation is successful
sudo docker run hello-world
```

## 2. Deploy the Application

Once Docker is installed and your code is on the VPS (e.g., via `git clone`), navigate to the project directory and run:

```bash
# Build and run the container in the background
sudo docker compose up -d --build
```

### Verification
You can check if the container is running with:
```bash
sudo docker ps
```

The application should now be accessible at `http://<your-vps-ip>:8000`.
