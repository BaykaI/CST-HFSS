import numpy as np
import tkinter as tk
from tkinter import filedialog
from control import db2mag, mag2db

class AntennaRP:
    def __init__(self, theta, f):
        self.theta = theta
        self.f = f

    def create(self):
        k = 2 * np.pi * self.f / 3e8
        rp = np.sinc(k/2*np.sin(self.theta*np.pi/180))
        return rp

    def readCSTfile(self, polarization):
        root = tk.Tk()
        root.withdraw()

        file_path = filedialog.askopenfilename()
        # tablenames = np.loadtxt(file_path, max_rows=2)
        data = np.loadtxt(file_path, skiprows=2)

        az = np.arange(data[0, 0], data[-1, 0]+abs(data[0, 0] - data[1, 0]), abs(data[0, 0] - data[1, 0]))
        el = np.arange(data[0, 1], data[-1, 1] + abs(data[0, 0] - data[1, 0]), abs(data[0, 0] - data[1, 0]))
        n_el = len(el)
        n_az = len(az)
        rp = np.zeros([n_el, n_az], dtype=complex)

        if polarization == 'cross':
            for ii in range(0, n_el):
                rp[ii, :] = db2mag((data[ii * n_az:n_az + n_az * ii, 5])) *\
                            np.exp(-1j * data[ii * n_az:n_az + n_az * ii, 6] * np.pi / 180)
        elif polarization == 'copolar':
            for ii in range(0, n_el):
                rp[ii, :] = db2mag((data[ii * n_az:n_az + n_az * ii, 3])) *\
                            np.exp(-1j * data[ii * n_az:n_az + n_az * ii, 4] * np.pi / 180)

        return rp, az, el
