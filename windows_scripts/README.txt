IoT Cipher Benchmark - Windows Scripts
=======================================

Prerequisites:
  - OpenSSH client must be installed on Windows
    (Windows 10/11 has it built-in, check: Settings > Apps > Optional Features > OpenSSH Client)
  - The Raspberry Pi VM must be running and accessible on the network

Scripts:
  setup_and_run.bat  - FIRST TIME ONLY: Copies files to Pi, installs dependencies, starts app
  start_app.bat      - Start the application (use after first setup)
  stop_app.bat       - Stop the application
  open_dashboard.bat - Open the web dashboard in your browser
  ssh_to_pi.bat      - Open an SSH terminal to the Raspberry Pi

Usage:
  1. Import the Raspberry Pi VM into VirtualBox/VMware
  2. Start the VM and note its IP address (run 'ip addr' on the Pi)
  3. Double-click setup_and_run.bat and enter the Pi's IP address
  4. The dashboard will open at http://<PI_IP>:5000

Default Raspberry Pi credentials:
  Username: pi
  Password: toor
