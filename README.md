# Lo Photo
**Lo**w resolution **Photo**booth

To add:
- [ ] hardware setup
- [ ] Poetry venv

## Notes on thermal printer setup

This is a common USB permissions issue on Linux. To fix this without requiring sudo, you'll need to add a udev rule that gives your user permission to access the USB device. Here's how to do it:

1. First, create a new udev rules file:
```bash
sudo nano /etc/udev/rules.d/99-thermal-printer.rules
```

2. Add this line to the file (adjust the vendor and product IDs to match your printer):
```
SUBSYSTEM=="usb", ATTRS{idVendor}=="04b8", ATTRS{idProduct}=="0202", MODE="0666", GROUP="dialout"
```

3. Make sure your user is in the dialout group:
```bash
sudo usermod -a -G dialout $USER
```

4. Reload the udev rules:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

5. Unplug and replug your printer

You'll need to log out and log back in for the group changes to take effect.

To find your exact vendor and product IDs, you can run:
```bash
lsusb
```
Look for a line mentioning your Epson printer. It will show something like `ID 04b8:0202`. The first number is the vendor ID, and the second is the product ID.


## Venv Stuff
Need to give venv access to system packages, using PyCam and what not



## List Camera configurations
Because the printer is low DPI, it is recommended to use the highest FPS configuration that has a width that is still bigger than the width that will be printed (for a smooth video feed).

```bash
```
libcamera-hello --list-cameras
```

Output:
```
```
```
Available cameras
-----------------
0 : imx708 [4608x2592 10-bit RGGB] (/base/axi/pcie@1000120000/rp1/i2c@88000/imx708@1a)
    Modes: 'SRGGB10_CSI2P' : 1536x864 [120.13 fps - (768, 432)/3072x1728 crop]
                             2304x1296 [56.03 fps - (0, 0)/4608x2592 crop]
                             4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]
```
```

