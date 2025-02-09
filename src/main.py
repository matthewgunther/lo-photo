#!/home/mjg/dev/lo-photo/.venv/bin/python3

from picamera2 import Picamera2
import cv2
import time


def main():

    # Create and configure the Picamera2 object for still image capture
    picam2 = Picamera2()
    config = picam2.create_still_configuration()  # For capturing a still image
    picam2.configure(config)

    # Start the camera
    picam2.start()

    time.sleep(2)

    for x in range(10):
        # Capture an image as a NumPy array (compatible with OpenCV)
        frame = picam2.capture_array()


        # # Save the image
        # cv2.imwrite("captured_image.jpg", frame)

        # (Optional) Display the image
        cv2.imshow("Captured Image", frame)
        cv2.waitKey(1000)
    cv2.destroyAllWindows()

    # Stop the camera
    picam2.stop()



if __name__ == "__main__":
    main()
