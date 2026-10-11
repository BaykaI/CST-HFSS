import numpy as np
from scipy import signal


class Signal:
    def __init__(self, signalType, U0, t_start, t_end, dt, f, df=0, T=0, Q=0):
        self.signalType = signalType  # тип сигнала
        self.U0 = U0  # амплитуда сигнала
        self.t_start = t_start  # время начала сигнала
        self.t_end = t_end  # время окончания сигнала
        self.dt = dt  # шаг дискретизации по времени
        self.f = f  # частота сигнала
        self.df = df  # частота девиации ЛЧМ сигнала
        self.T = T
        self.Q = Q
        # if len(args) > 5 and self.signalType == 'pcm':
        #     self.df = args[5]

    def create(self):
        t = np.arange(self.t_start, self.t_end, self.dt)
        s = np.zeros([len(t)])
        if self.signalType == 'simple':
            s = self.U0 * np.sin(2 * np.pi * t * self.f)
        elif self.signalType == 'lfm':
            s = self.U0 * np.sin(2 * np.pi * ((self.f-self.df) + t * self.f * self.df) * t)
        elif self.signalType == 'pulse':
            s = self.U0 * np.sin(2 * np.pi * t * self.f) * (signal.square(2 * np.pi / self.T * t, duty=self.Q) + 1) / 2
        return s

    def add_noise(self, s, sigma_noise):
        return s + sigma_noise ** 2 * np.random.randn(len(s))
