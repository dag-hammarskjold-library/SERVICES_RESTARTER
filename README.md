# System Service Restarter - CLI Version

A beautiful command-line Python application for restarting system services using `systemctl` with SSH authentication. This application provides a rich CLI interface to manage remote Linux services through SSH connections with support for multiple server configurations.

## 🚀 Features

- **Rich Command-Line Interface**: Beautiful terminal interface using Rich library
- **Multi-Server Configuration**: Manage multiple remote servers from one interface
- **SSH Authentication**: Secure connection using private key authentication
- **Service Management**: Restart, start, stop, and check status of system services
- **Configuration Persistence**: Save and load SSH connection settings
- **File Browser Integration**: Browse for private key files with GUI dialog
- **Real-time Progress**: View command execution progress with spinners
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Background Processing**: Non-blocking operations with threaded execution
- **Multiple Build Options**: Platform-specific build scripts for different systems
- **Automatic Permissions**: Build scripts automatically set proper file permissions

## 📋 Prerequisites

- Python 3.6 or higher
- pip (Python package installer)
- SSH private key file for authentication
- Target server with SSH access and sudo privileges

## 🛠️ Installation & Running

### **Option 1: Python Script Directly**

```bash
# Install dependencies
pip install -r requirements.txt

# Run the CLI application
python service_restarter_cli.py
```

### **Option 2: Interactive Mode**

```bash
# Start interactive CLI
python service_restarter_cli.py
```

### **Option 3: Quick Commands**

```bash
# Configure SSH settings
python service_restarter_cli.py --config

# Test connection
python service_restarter_cli.py --test

# Quick service operations
python service_restarter_cli.py --service nginx --action restart
python service_restarter_cli.py --service apache2 --action status
```

### **Option 4: Build Executables**

#### **For Unix/Linux/macOS:**
```bash
# Build Unix executable
python build_sh.py

# The executable will be created in the 'dist' folder
# Permissions are automatically set by the build script
cd dist && ./run_restarter.sh
```

#### **For Windows:**
```bash
# Build Windows executable
python build_bat.py

# The executable will be created in the 'dist' folder
cd dist && run_restarter.bat
```

### **🔧 Manual Permission Setup (if needed):**

If you encounter permission issues on Unix systems, you can manually set permissions:

```bash
# Make executable files executable
chmod +x dist/ServiceRestarterCLI
chmod +x dist/run_restarter.sh

# Or make all files in dist executable
chmod +x dist/*
```

## 📁 File Structure

```
service-restarter/
├── service_restarter_cli.py  # Main CLI application file
├── build_sh.py              # Unix/Linux/macOS build script
├── build_bat.py             # Windows build script
├── build_exe.py             # Generic build script
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── restarter_config.json   # Configuration file (created automatically)
```

## 🎯 Usage

### Starting the Application

Choose one of the following methods:

#### **For Unix/Linux/macOS:**
```bash
./run_restarter.sh
```

#### **For Windows:**
```cmd
# Using batch file
run_restarter.bat

# Using PowerShell
powershell -ExecutionPolicy Bypass -File run_restarter.ps1
```

#### **Build Executable:**
```bash
python build_exe.py
# Then run the executable from dist/ServiceRestarter(.exe)
```

### Configuration Steps

1. **Enter Connection Details**:
   - **Hostname/IP**: The IP address or hostname of your target server
   - **Username**: SSH username for the target server
   - **Port**: SSH port (default: 22)
   - **Private Key Path**: Path to your SSH private key file

2. **Save Configuration**: Click "Save Configuration" to store your settings

3. **Test Connection**: Click "Test Connection" to verify SSH connectivity

4. **Manage Services**: Enter a service name and use the control buttons:
   - **Restart Service**: Restart the specified service
   - **Start Service**: Start the specified service
   - **Stop Service**: Stop the specified service
   - **Check Status**: View the current status of the service

### Example Service Names

Common system services you might want to manage:
- `nginx` - Web server
- `apache2` - Apache web server
- `mysql` - MySQL database
- `postgresql` - PostgreSQL database
- `docker` - Docker daemon
- `ssh` - SSH service
- `ufw` - Firewall service

## 🔧 Configuration File

The application automatically creates a `restarter_config.json` file to store your settings:

```json
{
  "hostname": "192.168.1.100",
  "username": "admin",
  "port": 22,
  "private_key_path": "/path/to/your/private_key.pem"
}
```

## 🔒 Security Considerations

- **Private Key Security**: Keep your private key file secure and never share it
- **File Permissions**: Set appropriate permissions on your private key (600)
- **Server Access**: Ensure the SSH user has sudo privileges for systemctl commands
- **Network Security**: Use SSH over secure networks or VPN connections

## 🐛 Troubleshooting

### Common Issues

1. **"Connection error"**:
   - Verify the hostname/IP address is correct
   - Check if SSH is running on the target server
   - Ensure the port number is correct
   - Verify the private key file path

2. **"Auth fail"**:
   - Check if the private key file exists and is readable
   - Verify the public key is added to the server's authorized_keys
   - Ensure the private key file has correct permissions (600)

3. **"Permission denied" for systemctl commands**:
   - Ensure the SSH user has sudo privileges
   - Check if the user is in the sudo group
   - Verify sudoers configuration allows systemctl commands

4. **"Service not found"**:
   - Verify the service name is correct
   - Check if the service is installed on the target system
   - Use `systemctl list-units --type=service` to see available services

5. **"Permission denied" when running executable**:
   - The build scripts automatically set permissions, but if you encounter issues:
   ```bash
   chmod +x dist/ServiceRestarterCLI
   chmod +x dist/run_restarter.sh
   ```

### Platform-Specific Issues

#### **macOS:**
- If you get "externally-managed-environment" error, the runners will automatically create a virtual environment
- Make sure you have tkinter support: `brew install python-tk`

#### **Windows:**
- If PowerShell execution is blocked, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Make sure Python is added to PATH during installation

#### **Linux:**
- Install tkinter: `sudo apt-get install python3-tk` (Ubuntu/Debian) or `sudo yum install tkinter` (CentOS/RHEL)

### Debug Mode

Enable debug logging by modifying the logging level in `service_restarter.py`:

```python
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
```

## 📦 Dependencies

- **paramiko**: SSH protocol implementation
- **cryptography**: Cryptographic recipes and primitives
- **bcrypt**: Password hashing library
- **pynacl**: Python binding to the Networking and Cryptography library

## 🔄 Commands Executed

The application executes the following systemctl commands on the target server:

- **Restart**: `sudo systemctl restart <service_name>`
- **Start**: `sudo systemctl start <service_name>`
- **Stop**: `sudo systemctl stop <service_name>`
- **Status**: `systemctl status <service_name>`

## 🚀 Building Executable

To create a standalone executable that doesn't require Python:

```bash
# Run the build script
python build_exe.py

# The executable will be created in the 'dist' folder
# For Windows: dist/ServiceRestarter.exe
# For Unix/Linux/macOS: dist/ServiceRestarter
```

### Executable Features:
- **No Python Required**: Users don't need Python installed
- **Single File**: All dependencies bundled into one executable
- **Cross-Platform**: Build on any platform for that platform
- **GUI Application**: Runs as a proper GUI application

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the application.

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues or need help:

1. Check the troubleshooting section above
2. Review the application logs in the output area
3. Ensure all prerequisites are met
4. Verify your SSH configuration
5. Try different runners if one doesn't work

---

**Note**: This application requires sudo privileges on the target server to execute systemctl commands. Make sure your SSH user has the necessary permissions.
