# 2022 - LambdaConcept - po@lambdaconcept.com

import time
import serial

def main():
    sdev = serial.Serial("/dev/ttyUSB2", baudrate=3e6)
    sdev.reset_input_buffer()

    # sdev.write(bytearray([0]))
    # time.sleep(2)

    for i in range(256):
        print(i)
        # sdev.write(bytearray([0]))
        # time.sleep(0.1)
        sdev.write(bytearray([i]))
        time.sleep(0.025)

    sdev.write(bytearray([64]))
    print(64)
    time.sleep(2)

    sdev.write(bytearray([128]))
    print(128)
    time.sleep(2)

    sdev.write(bytearray([192]))
    print(192)
    time.sleep(2)

    # sdev.write(bytearray([255]))
    # print(255)
    # time.sleep(2)

    # for i in range(256):
    #     print(i)
    #     sdev.write(bytearray([i]))
    #     time.sleep(0.025)
    # time.sleep(3)
    # for i in range(255, 0, -1):
    #     print(i)
    #     sdev.write(bytearray([i]))
    #     time.sleep(0.025)

    # sdev.write(bytearray([0]))
    # time.sleep(1)

    sdev.close()

if __name__ == "__main__":
    main()
