#!/usr/bin/env python3
"""
System Service Restarter - CLI Version with Rich
A beautiful command-line interface for restarting system services using systemctl with SSH authentication.
"""

import json
import os
import threading
import paramiko
from datetime import datetime
import logging
from typing import Optional, Dict, Any, List
import argparse
import sys
from pathlib import Path

# Rich imports for beautiful CLI
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text
from rich.align import Align
from rich.layout import Layout
from rich.live import Live
from rich import box
from rich.syntax import Syntax

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Rich console
console = Console()

class SshConfig:
    """Configuration class for SSH connection settings"""
    def __init__(self, name: str = "", hostname: str = "", username: str = "", port: int = 22, private_key_path: str = ""):
        self.name = name
        self.hostname = hostname
        self.username = username
        self.port = port
        self.private_key_path = private_key_path
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            'name': self.name,
            'hostname': self.hostname,
            'username': self.username,
            'port': self.port,
            'private_key_path': self.private_key_path
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SshConfig':
        """Create config from dictionary"""
        return cls(
            name=data.get('name', ''),
            hostname=data.get('hostname', ''),
            username=data.get('username', ''),
            port=data.get('port', 22),
            private_key_path=data.get('private_key_path', '')
        )

class SshService:
    """Service class for handling SSH connections and command execution"""
    
    def __init__(self, config: SshConfig):
        self.config = config
    
    def execute_command(self, command: str) -> str:
        """Execute a command via SSH"""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Connect using private key
            ssh.connect(
                hostname=self.config.hostname,
                username=self.config.username,
                port=self.config.port,
                key_filename=self.config.private_key_path,
                timeout=10
            )
            
            logger.info(f"Connected to {self.config.hostname}:{self.config.port}")
            
            # Execute command
            stdin, stdout, stderr = ssh.exec_command(command)
            
            # Get output
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')
            
            ssh.close()
            
            if error:
                return f"Error: {error}"
            
            return output if output else "Command executed successfully"
            
        except Exception as e:
            logger.error(f"SSH connection error: {e}")
            return f"Connection error: {str(e)}"
    
    def test_connection(self) -> str:
        """Test SSH connection"""
        return self.execute_command("echo 'Connection test successful'")
    
    def restart_service(self, service_name: str) -> str:
        """Restart a system service"""
        return self.execute_command(f"sudo systemctl restart {service_name}")
    
    def start_service(self, service_name: str) -> str:
        """Start a system service"""
        return self.execute_command(f"sudo systemctl start {service_name}")
    
    def stop_service(self, service_name: str) -> str:
        """Stop a system service"""
        return self.execute_command(f"sudo systemctl stop {service_name}")
    
    def check_service_status(self, service_name: str) -> str:
        """Check the status of a system service"""
        return self.execute_command(f"systemctl status {service_name}")
    
    def list_services(self) -> str:
        """List all system services"""
        return self.execute_command("systemctl list-units --type=service --no-pager")

class ConfigService:
    """Service class for managing configuration file operations"""
    
    CONFIG_FILE = "restarter_config.json"
    
    @classmethod
    def load_configs(cls) -> List[SshConfig]:
        """Load all configurations from JSON file"""
        configs = []
        
        try:
            if os.path.exists(cls.CONFIG_FILE):
                with open(cls.CONFIG_FILE, 'r') as f:
                    data = json.load(f)
                    
                    # Handle both old single config format and new multi-config format
                    if isinstance(data, dict):
                        if 'configs' in data:
                            # New multi-config format
                            for config_data in data['configs']:
                                configs.append(SshConfig.from_dict(config_data))
                        else:
                            # Old single config format - convert to new format
                            old_config = SshConfig.from_dict(data)
                            old_config.name = "Default Server"
                            configs.append(old_config)
                    
                    logger.info(f"Loaded {len(configs)} configuration(s) from file")
            else:
                logger.info("No configuration file found")
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
        
        return configs
    
    @classmethod
    def save_configs(cls, configs: List[SshConfig]) -> bool:
        """Save all configurations to JSON file"""
        try:
            data = {
                'configs': [config.to_dict() for config in configs]
            }
            
            with open(cls.CONFIG_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Saved {len(configs)} configuration(s) to file")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return False
    
    @classmethod
    def load_config(cls) -> SshConfig:
        """Load first configuration (for backward compatibility)"""
        configs = cls.load_configs()
        if configs:
            return configs[0]
        return SshConfig()
    
    @classmethod
    def save_config(cls, config: SshConfig) -> bool:
        """Save single configuration (for backward compatibility)"""
        configs = cls.load_configs()
        if configs:
            configs[0] = config
        else:
            configs = [config]
        return cls.save_configs(configs)

class ServiceRestarterCLI:
    """Main CLI class for the service restarter application"""
    
    def __init__(self):
        self.configs = ConfigService.load_configs()
        self.current_config = self.configs[0] if self.configs else SshConfig()
        self.ssh_service = None
        
    def show_banner(self):
        """Display application banner"""
        banner = Text()
        banner.append("🚀 System Service Restarter - CLI Version", style="bold blue")
        banner.append("\n", style="white")
        banner.append("Manage remote Linux services via SSH", style="italic green")
        
        panel = Panel(
            Align.center(banner),
            border_style="blue",
            box=box.ROUNDED
        )
        console.print(panel)
    
    def browse_private_key(self) -> Optional[str]:
        """Browse for private key file using system file dialog"""
        try:
            # Try to use tkinter file dialog if available
            import tkinter as tk
            from tkinter import filedialog
            
            # Create a hidden root window
            root = tk.Tk()
            root.withdraw()  # Hide the main window
            
            # Open file dialog
            filename = filedialog.askopenfilename(
                title="Select Private Key File",
                filetypes=[
                    ("Private Key Files", "*.pem *.key *.id_rsa"),
                    ("All Files", "*.*")
                ],
                initialdir=os.path.expanduser("~/.ssh")
            )
            
            root.destroy()
            
            if filename:
                return filename
            else:
                console.print("[yellow]No file selected[/yellow]")
                return None
                
        except ImportError:
            # Fallback to manual input if tkinter is not available
            console.print("[yellow]File browser not available. Please enter the path manually.[/yellow]")
            return Prompt.ask("Enter private key path")
        except Exception as e:
            console.print(f"[red]Error opening file browser: {e}[/red]")
            return Prompt.ask("Enter private key path")
    
    def show_config_table(self):
        """Display current configuration in a table"""
        table = Table(title="Current Configuration", box=box.ROUNDED)
        table.add_column("Setting", style="cyan", no_wrap=True)
        table.add_column("Value", style="green")
        
        table.add_row("Name", self.current_config.name or "Not set")
        table.add_row("Hostname", self.current_config.hostname or "Not set")
        table.add_row("Username", self.current_config.username or "Not set")
        table.add_row("Port", str(self.current_config.port))
        table.add_row("Private Key", self.current_config.private_key_path or "Not set")
        
        console.print(table)
    
    def show_configs_table(self):
        """Display all configurations in a table"""
        if not self.configs:
            console.print("[yellow]No configurations found[/yellow]")
            return
        
        table = Table(title="Available Server Configurations", box=box.ROUNDED)
        table.add_column("#", style="cyan", no_wrap=True)
        table.add_column("Name", style="blue", no_wrap=True)
        table.add_column("Hostname", style="green")
        table.add_column("Username", style="yellow")
        table.add_column("Port", style="magenta", no_wrap=True)
        
        for i, config in enumerate(self.configs, 1):
            current_marker = " → " if config == self.current_config else ""
            table.add_row(
                str(i),
                f"{current_marker}{config.name}",
                config.hostname,
                config.username,
                str(config.port)
            )
        
        console.print(table)
    
    def get_configuration(self):
        """Interactive configuration setup"""
        console.print("\n[bold yellow]Configuration Setup[/bold yellow]")
        console.print("Enter your SSH connection details:\n")
        
        # Get server name
        server_name = Prompt.ask("Server Name", default=self.current_config.name or "My Server")
        
        # Get connection details
        hostname = Prompt.ask("Hostname/IP", default=self.current_config.hostname)
        username = Prompt.ask("Username", default=self.current_config.username)
        
        # Safe port conversion
        try:
            port = int(Prompt.ask("Port", default=str(self.current_config.port)))
        except ValueError:
            console.print("[red]❌ Invalid port number. Using default port 22.[/red]")
            port = 22
        
        # Private key selection
        console.print("\n[bold cyan]Private Key Selection[/bold cyan]")
        console.print("1. Browse for private key file")
        console.print("2. Enter path manually")
        key_choice = Prompt.ask("Choose option", choices=["1", "2"])
        
        if key_choice == "1":
            private_key_path = self.browse_private_key()
            if not private_key_path:
                return False
        else:
            private_key_path = Prompt.ask("Private Key Path", default=self.current_config.private_key_path)
        
        # Validate private key path
        if private_key_path and not os.path.exists(private_key_path):
            console.print(f"[red]Warning: Private key file not found at {private_key_path}[/red]")
            if not Confirm.ask("Continue anyway?"):
                return False
        
        # Create new config
        new_config = SshConfig(
            name=server_name,
            hostname=hostname,
            username=username,
            port=port,
            private_key_path=private_key_path
        )
        
        # Check if config with same name exists
        existing_index = None
        for i, config in enumerate(self.configs):
            if config.name == server_name:
                existing_index = i
                break
        
        if existing_index is not None:
            if Confirm.ask(f"Configuration '{server_name}' already exists. Overwrite?"):
                self.configs[existing_index] = new_config
            else:
                return False
        else:
            self.configs.append(new_config)
        
        # Save all configurations
        if ConfigService.save_configs(self.configs):
            self.current_config = new_config
            console.print(f"[green]✅ Configuration '{server_name}' saved successfully![/green]")
            self.ssh_service = SshService(self.current_config)
            return True
        else:
            console.print("[red]❌ Failed to save configuration[/red]")
            return False
    
    def select_configuration(self):
        """Select from available configurations"""
        if not self.configs:
            console.print("[yellow]No configurations available. Please create one first.[/yellow]")
            return False
        
        self.show_configs_table()
        
        while True:
            try:
                choice = Prompt.ask(f"Select configuration (1-{len(self.configs)})")
                index = int(choice) - 1
                
                if 0 <= index < len(self.configs):
                    self.current_config = self.configs[index]
                    self.ssh_service = SshService(self.current_config)
                    console.print(f"[green]✅ Switched to configuration: {self.current_config.name}[/green]")
                    return True
                else:
                    console.print("[red]Invalid selection. Please try again.[/red]")
            except ValueError:
                console.print("[red]Please enter a valid number.[/red]")
    
    def manage_configurations(self):
        """Manage server configurations"""
        while True:
            console.print("\n[bold blue]Configuration Management[/bold blue]")
            
            menu_table = Table(box=box.SIMPLE)
            menu_table.add_column("Option", style="cyan", no_wrap=True)
            menu_table.add_column("Description", style="white")
            
            menu_table.add_row("1", "Create New Configuration")
            menu_table.add_row("2", "Select Configuration")
            menu_table.add_row("3", "View All Configurations")
            menu_table.add_row("4", "Edit Current Configuration")
            menu_table.add_row("5", "Delete Configuration")
            menu_table.add_row("0", "Back to Main Menu")
            
            console.print(menu_table)
            
            choice = Prompt.ask("\nSelect an option", choices=["0", "1", "2", "3", "4", "5"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.get_configuration()
            elif choice == "2":
                self.select_configuration()
            elif choice == "3":
                self.show_configs_table()
            elif choice == "4":
                self.get_configuration()  # Reuse configuration setup
            elif choice == "5":
                self.delete_configuration()
    
    def delete_configuration(self):
        """Delete a configuration"""
        if not self.configs:
            console.print("[yellow]No configurations to delete.[/yellow]")
            return
        
        self.show_configs_table()
        
        try:
            choice = Prompt.ask(f"Select configuration to delete (1-{len(self.configs)})")
            index = int(choice) - 1
            
            if 0 <= index < len(self.configs):
                config_to_delete = self.configs[index]
                if Confirm.ask(f"Are you sure you want to delete '{config_to_delete.name}'?"):
                    del self.configs[index]
                    
                    # If we deleted the current config, switch to first available
                    if config_to_delete == self.current_config:
                        self.current_config = self.configs[0] if self.configs else SshConfig()
                        self.ssh_service = SshService(self.current_config) if self.configs else None
                    
                    ConfigService.save_configs(self.configs)
                    console.print(f"[green]✅ Configuration '{config_to_delete.name}' deleted successfully![/green]")
                else:
                    console.print("[yellow]Deletion cancelled.[/yellow]")
            else:
                console.print("[red]Invalid selection.[/red]")
        except ValueError:
            console.print("[red]Please enter a valid number.[/red]")
    
    def test_connection(self):
        """Test SSH connection with progress indicator"""
        if not self.ssh_service:
            console.print("[red]❌ No SSH service configured. Please set up configuration first.[/red]")
            return False
        
        console.print(f"\n[bold yellow]Testing SSH Connection to {self.current_config.name}...[/bold yellow]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Connecting to server...", total=None)
            
            def test_connection_thread():
                try:
                    result = self.ssh_service.test_connection()
                    progress.update(task, description="Connection test completed")
                    
                    if "successful" in result.lower():
                        console.print(f"\n[green]✅ Connection to '{self.current_config.name}' successful![/green]")
                        console.print(f"[dim]{result}[/dim]")
                        return True
                    else:
                        console.print(f"\n[red]❌ Connection to '{self.current_config.name}' failed:[/red]")
                        console.print(f"[red]{result}[/red]")
                        return False
                except Exception as e:
                    progress.update(task, description="Connection test failed")
                    console.print(f"\n[red]❌ Error: {e}[/red]")
                    return False
            
            # Run in thread to show progress
            import threading
            thread = threading.Thread(target=test_connection_thread)
            thread.start()
            thread.join()
    
    def service_management_menu(self):
        """Interactive service management menu"""
        while True:
            console.print("\n[bold blue]Service Management Menu[/bold blue]")
            
            # Create menu table
            menu_table = Table(box=box.SIMPLE)
            menu_table.add_column("Option", style="cyan", no_wrap=True)
            menu_table.add_column("Description", style="white")
            
            menu_table.add_row("1", "Restart Service")
            menu_table.add_row("2", "Start Service")
            menu_table.add_row("3", "Stop Service")
            menu_table.add_row("4", "Check Service Status")
            menu_table.add_row("5", "List All Services")
            menu_table.add_row("6", "Test Connection")
            menu_table.add_row("7", "Manage Server Configurations")
            menu_table.add_row("8", "Switch Server Configuration")
            menu_table.add_row("0", "Exit")
            
            console.print(menu_table)
            
            choice = Prompt.ask("\nSelect an option", choices=["0", "1", "2", "3", "4", "5", "6", "7", "8"])
            
            if choice == "0":
                console.print("[yellow]👋 Goodbye![/yellow]")
                break
            elif choice == "1":
                self.restart_service()
            elif choice == "2":
                self.start_service()
            elif choice == "3":
                self.stop_service()
            elif choice == "4":
                self.check_service_status()
            elif choice == "5":
                self.list_services()
            elif choice == "6":
                self.test_connection()
            elif choice == "7":
                self.manage_configurations()
            elif choice == "8":
                self.select_configuration()
    
    def get_service_name(self) -> Optional[str]:
        """Get service name from user"""
        service_name = Prompt.ask("Enter service name")
        if not service_name.strip():
            console.print("[red]❌ Service name cannot be empty[/red]")
            return None
        return service_name.strip()
    
    def execute_service_command(self, action: str, command_func):
        """Execute a service command with progress indicator"""
        if not self.ssh_service:
            console.print("[red]❌ No SSH service configured. Please set up configuration first.[/red]")
            return
        
        service_name = self.get_service_name()
        if not service_name:
            return
        
        console.print(f"\n[bold yellow]{action} {service_name}...[/bold yellow]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task(f"{action} {service_name}...", total=None)
            
            def execute_thread():
                try:
                    result = command_func(service_name)
                    progress.update(task, description=f"{action} completed")
                    
                    # Display result in a panel
                    result_panel = Panel(
                        result,
                        title=f"{action} Result",
                        border_style="green" if "error" not in result.lower() else "red"
                    )
                    console.print(result_panel)
                    
                except Exception as e:
                    progress.update(task, description=f"{action} failed")
                    console.print(f"[red]❌ Error: {e}[/red]")
            
            thread = threading.Thread(target=execute_thread)
            thread.start()
            thread.join()
    
    def restart_service(self):
        """Restart a service"""
        self.execute_service_command("Restarting", self.ssh_service.restart_service)
    
    def start_service(self):
        """Start a service"""
        self.execute_service_command("Starting", self.ssh_service.start_service)
    
    def stop_service(self):
        """Stop a service"""
        self.execute_service_command("Stopping", self.ssh_service.stop_service)
    
    def check_service_status(self):
        """Check service status"""
        self.execute_service_command("Checking status of", self.ssh_service.check_service_status)
    
    def list_services(self):
        """List all services"""
        if not self.ssh_service:
            console.print("[red]❌ No SSH service configured. Please set up configuration first.[/red]")
            return
        
        console.print("\n[bold yellow]Fetching service list...[/bold yellow]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Fetching services...", total=None)
            
            def fetch_services():
                try:
                    result = self.ssh_service.list_services()
                    progress.update(task, description="Services fetched")
                    
                    # Display services in a panel
                    services_panel = Panel(
                        result,
                        title="System Services",
                        border_style="blue"
                    )
                    console.print(services_panel)
                    
                except Exception as e:
                    progress.update(task, description="Failed to fetch services")
                    console.print(f"[red]❌ Error: {e}[/red]")
            
            thread = threading.Thread(target=fetch_services)
            thread.start()
            thread.join()
    
    def run(self):
        """Main CLI application loop"""
        self.show_banner()
        
        # Show current configuration
        self.show_config_table()
        
        # Check if we have any configurations
        if not self.configs:
            console.print("\n[yellow]⚠️  No server configurations found.[/yellow]")
            if Confirm.ask("Would you like to create your first server configuration?"):
                if not self.get_configuration():
                    console.print("[red]❌ Configuration failed. Exiting.[/red]")
                    return
        elif not all([self.current_config.hostname, self.current_config.username, self.current_config.private_key_path]):
            console.print("\n[yellow]⚠️  Current configuration is incomplete.[/yellow]")
            if Confirm.ask("Would you like to configure now?"):
                if not self.get_configuration():
                    console.print("[red]❌ Configuration failed. Exiting.[/red]")
                    return
        else:
            self.ssh_service = SshService(self.current_config)
            console.print(f"[green]✅ Configuration '{self.current_config.name}' loaded successfully![/green]")
        
        # Start service management menu
        self.service_management_menu()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="System Service Restarter CLI")
    parser.add_argument("--config", action="store_true", help="Configure SSH settings")
    parser.add_argument("--test", action="store_true", help="Test SSH connection")
    parser.add_argument("--service", help="Service name for quick operations")
    parser.add_argument("--action", choices=["restart", "start", "stop", "status"], 
                       help="Action to perform on service")
    
    args = parser.parse_args()
    
    cli = ServiceRestarterCLI()
    
    if args.config:
        cli.get_configuration()
    elif args.test:
        cli.test_connection()
    elif args.service and args.action:
        # Quick command mode
        if not cli.ssh_service:
            cli.get_configuration()
        
        if args.action == "restart":
            cli.ssh_service.restart_service(args.service)
        elif args.action == "start":
            cli.ssh_service.start_service(args.service)
        elif args.action == "stop":
            cli.ssh_service.stop_service(args.service)
        elif args.action == "status":
            cli.ssh_service.check_service_status(args.service)
    else:
        # Interactive mode
        cli.run()

if __name__ == "__main__":
    main()
