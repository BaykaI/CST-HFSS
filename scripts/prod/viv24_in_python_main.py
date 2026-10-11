import numpy
import numpy as np

from Signal import *
from AntennaRP import *
import matplotlib
import matplotlib.pyplot as plt
from scipy.fft import fft, fftfreq, fftshift, ifft, rfft
from mpl_toolkits import mplot3d
from control import db2mag, mag2db

matplotlib.use('TkAgg')  # для корректной работы plot


# Отображение спектр сигнала
def plot_spectrum(signal_array, t_d_us):
    # plt.figure()
    signal = signal_array
    n_signal = len(signal) + 1
    t_window = n_signal * t_d_us
    f_step_mhz = 1 / t_window
    if n_signal % 2 == 0:
        f_axis = np.arange(0, (n_signal + 1) * f_step_mhz / 2, f_step_mhz)
        tmp_axis = np.flip(f_axis[2:]) * (-1)
        f_axis = np.append(tmp_axis, f_axis)
    else:
        print('нечетное число отсчетов')
        f_axis = np.arange(0, n_signal * f_step_mhz / 2, f_step_mhz)
        tmp_axis = np.flip(f_axis[1:]) * (-1)
        f_axis = np.append(tmp_axis, f_axis)
    signal_spectrum = 1 / n_signal * fft(signal, n_signal)
    signal_spectrum_single = 2 * fftshift(abs(signal_spectrum))
    plt.plot(f_axis[round(len(f_axis) / 2) - 1:] * 1e-9,
             signal_spectrum_single[round(len(f_axis) / 2) - 1:])  # построение графика
    plt.xlabel("Частота, ГГц")
    plt.ylabel("Амплитуда, попугаи")
    plt.grid()


if __name__ == '__main__':
    N = 8192*8  # количество отсчётов
    t_start = 0  # время начала сигнала, с
    dt = 16e-6/N  # шаг дискретизации по времени, с 1e-12
    t_end = 16e-6 + dt  # время окончания сигнала, с 1e-7
    # t_end = 16e-6
    # dt = (t_end-t_start)/N
    f_s = 5e9  # частота сигнала, Гц
    f_h = 4.9e9  # частота гетеродина, Гц
    f = f_s - f_h  # промежуточная частота сигнала
    U0 = 10

    t = np.arange(t_start, t_end, dt)
    s = Signal('simple', U0, t_start, t_end, dt, f)
    signal = s.create()

    s2 = Signal('lfm', U0, t_start, t_end, dt, f, 1e4)  # Реальная частота девиации делится на 3e3
    signal = s2.create()
    #
    # s3 = Signal('pulse', U0, t_start, t_end, dt, f, 1e4, 4/f, 0.5)  # Реальная частота девиации делится на 3e3
    # signal = s3.create()

    plt.figure()
    plt.title("Name")
    plt.subplot(2, 1, 1)
    plt.xlabel("t, мкc")
    plt.ylabel("Амплитуда, попугаи")
    plt.plot(t * 1e6, signal)
    plt.grid()
    plt.xlim([0, 8 / f * 1e6])

    plt.subplot(2, 1, 2)
    plot_spectrum(signal, dt)
    plt.xlim([0.5 * f * 1e-9, 1.5 * f * 1e-9])

    # signal = s.add_noise(signal, 2)  # добавление шума

    # plt.subplot(2, 2, 3)
    # plt.xlabel("t, мкc")
    # plt.ylabel("Амплитуда, попугаи")
    # plt.plot(t * 1e6, signal)
    # plt.xlim([0, 8 / f * 1e6])
    # plt.grid()
    # plt.subplot(2, 2, 4)
    # plot_spectrum(signal, dt)
    # plt.xlim([0.5 * f * 1e-9, 1.5 * f * 1e-9])
    # # plt.show()

    az = np.array([])
    a = AntennaRP(az, f)
    [RP, az, el] = a.readCSTfile('cross')

    n_az = len(az)
    n_el = len(el)

    elCut = 91
    alpha = 0
    d = 150/150  # отношение расстояния между антеннами к половине длины волны
    # RP_1 = np.array([0, 360])
    RP_1 = RP[elCut, :]
    RP_2 = RP_1

    # RP_1 = np.roll(RP_1, alpha, axis=0)
    # RP_2 = np.roll(RP_2, -alpha, axis=0)

    # F1 = RP_1 * np.exp(1j * np.pi * d * np.sin(az * np.pi / 180) / 2)
    # F2 = RP_2 * np.exp(-1j * np.pi * d * np.sin(az * np.pi / 180) / 2)
    # F1 = np.roll(F1, alpha, axis=0)
    # F2 = np.roll(F2, -alpha, axis=0)

    FF1 = np.zeros(n_az*n_el, dtype=complex).reshape(n_el, n_az)
    FF2 = np.zeros(n_az * n_el, dtype=complex).reshape(n_el, n_az)
    for ii in range(0, n_el):
        FF1[ii, :] = RP[ii, :] * np.exp(1j * np.pi * d * np.sin(az * np.pi / 180) / 2)
        FF2[ii, :] = RP[ii, :] * np.exp(-1j * np.pi * d * np.sin(az * np.pi / 180) / 2)
    FF1 = np.roll(FF1, alpha, axis=1)
    FF2 = np.roll(FF2, -alpha, axis=1)

    F1 = FF1[elCut, :]
    F2 = FF2[elCut, :]

    Fsum = F1 + F2
    Fdiff = F1 - F2
    Fsum_dB = mag2db(abs(Fsum))
    Fdiff_dB = mag2db(abs(Fdiff))
    Fsum_dB[Fsum_dB == float('-inf')] = -80
    Fdiff_dB[Fdiff_dB == float('-inf')] = -80

    a = 1.1
    b = 2.5
    approx = np.arctan(a * az * np.pi / 180) * 180 / np.pi * b

    plt.figure()
    plt.xticks(np.arange(-180, 180, 30))
    plt.subplot(2, 1, 1)
    plt.ylim([-30, 15])
    plt.grid()
    plt.plot(az, mag2db(abs(F1)))
    plt.plot(az, mag2db(abs(F2)))
    plt.plot(az, Fsum_dB)
    plt.plot(az, Fdiff_dB)
    plt.legend(['ДН 1-ой антенны', 'ДН 2-ой антенны', 'Суммарная ДН', 'Разностная ДН'])
    plt.xlabel('Азимут, град.')
    plt.ylabel('КУ, дБ')
    plt.subplot(2, 1, 2)
    plt.grid()
    plt.plot(az, np.angle(F1 + F2, deg=True))
    plt.plot(az, np.angle(F1 / F2, deg=True))
    plt.plot(az, approx)
    plt.legend(['Суммарная ДН', 'Разностная ДН', 'Аппроксимация'])
    plt.xlabel('Азимут, град.')
    plt.ylabel('Фаза, град.')
    plt.axvline(-60, linestyle='--', color='black')
    plt.axvline(60, linestyle='--', color='black')

    '''===========Построение ДН кольцевого пеленгатора==========='''
    # plt.figure()
    # for ii in range(-2, 4):
    #     plt.polar(az*np.pi/180, np.roll(mag2db(abs(Fsum)), ii*60))
    #
    '''=========================================================='''

    '''===========Сигнал на выходе антенной системы==========='''
    # S = np.ones(n_el*n_az*(N+1)).reshape(n_el, n_az, N+1)\
    #     * np.random.randn(n_el*n_az*(N+1)).reshape(n_el, n_az, N+1)\
    #     * np.exp(1j * np.random.randn(n_el*n_az*(N+1)).reshape(n_el, n_az, N+1)) / (N+1)

    theta = -20
    elevation = 0

    # S[elevation, theta, :] = signal
    # SF1 = np.zeros(N + 1, dtype=complex)
    # SF2 = np.zeros(N + 1, dtype=complex)
    # for ii in range(0, N+1):
    #     SF1[ii] = np.sum(np.dot(S[:, :, ii], np.transpose(FF1)))
    #     SF2[ii] = np.sum(np.dot(S[:, :, ii], np.transpose(FF2)))

    S1 = signal * FF1[el == elevation, az == theta] + np.random.randn(len(signal))*0.5 * FF1[el == elevation, az == theta]
    S2 = signal * FF2[el == elevation, az == theta] + np.random.randn(len(signal))*0.5 * FF2[el == elevation, az == theta]
    # S1 = SF1
    # S2 = SF2

    # plt.figure()
    # plot_spectrum(S1+S2, dt)
    # plt.figure()
    # plot_spectrum(S1, dt)
    # plt.figure()
    # plot_spectrum(S2, dt)
    '''========================================='''
    # N = len(S1) + 1
    t_window = N * dt
    f_step = 1 / t_window
    if N % 2 == 0:
        f_axis = np.arange(0, (N + 1) * f_step / 2, f_step)
        tmp_axis = np.flip(f_axis[2:]) * (-1)
        f_axis = np.append(tmp_axis, f_axis)
    else:
        f_axis = np.arange(0, N * f_step / 2, f_step)
        tmp_axis = np.flip(f_axis[1:]) * (-1)
        f_axis = np.append(tmp_axis, f_axis)

    S1_spectrum = 1/N * fftshift(fft(S1, N))
    S2_spectrum = 1/N * fftshift(fft(S2, N))

    S1_spectrum_single = 2 * S1_spectrum[round(len(f_axis)/2) - 1:]
    S2_spectrum_single = 2 * S2_spectrum[round(len(f_axis)/2) - 1:]
    S_spectrum_single = S1_spectrum_single + S2_spectrum_single

    plt.figure()
    plt.subplot(2, 1, 1)
    plt.plot(f_axis[round(len(f_axis) / 2) - 1:] + f_h, mag2db(abs(S_spectrum_single)))
    plt.grid()
    plt.subplot(2, 1, 2)
    plt.plot(f_axis[round(len(f_axis) / 2) - 1:] + f_h, np.angle(S1_spectrum_single / S2_spectrum_single, deg=True))
    plt.grid()

    Smax1 = S1_spectrum_single[(abs(S1_spectrum_single) == max(abs(S1_spectrum_single)))+1]
    Smax2 = S2_spectrum_single[(abs(S2_spectrum_single) == max(abs(S2_spectrum_single)))+1]

    delta_phi = np.angle(Smax1 / Smax2, deg=True)
    pel = 1 / a * np.tan(delta_phi / b * np.pi / 180) * 180 / np.pi

    print(f'Разность фаз на выходе АС: {delta_phi[0]}°')
    print(f'Пеленг: {pel[0]}°')
    print(f'Ошибка: {theta-pel[0]}°')

    plt.show()
