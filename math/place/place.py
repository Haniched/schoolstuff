import pandas as pd
import numpy as np
from scipy.integrate import quad
from scipy.signal import butter, filtfilt

# Data calling
place = "E1-06"
distance = 20 # meters
dt = pd.read_csv(f'Acceleration {place}.csv')
t =  dt['Time (s)']
acc = dt['Linear Acceleration x (m/s^2)']

# time integers for function 
t0 = t.values[0]
t_end = t.values[-1]
delta_t = t_end - t0

# offset
a_mean = acc.mean()
acc = acc - a_mean

# sample freq
fs = 1 / np.mean(np.diff(t))

# bandpass filter
def bandpass_filter(data, fs, lowcut, highcut, order=4):
    nyq = 0.5 * fs
    b, a = butter(order, [lowcut / nyq, highcut / nyq], btype='band')
    return filtfilt(b, a, data)

acc = bandpass_filter(acc, lowcut=0.07, highcut=3, fs=fs)

# acceleration function 
a_coef = np.polyfit(t, acc, deg=3)
a_func = np.poly1d(a_coef)
a_mean = np.mean(acc)

# speed v(t) = a(t)dt
def v(t):
    result, _ = quad(a_func, t0, t)
    return result

# distance s(t) = v(t)dt
def s(t):
    result, _ = quad(v, t0, t) 
    return result

vt = v(t_end) 
st = s(t_end)

# error 
err = abs(st/distance)
err = (err/distance)*100

# a(t) = v'(t)
a_dev = (v(t0 + delta_t) - v(t0)) / delta_t

print(f"Destination {place}")
print(f"Speed: {vt:.2f}m/s")
print(f"Distance: {st:.2f}m")
print(f"Actual average: {a_mean:.3f}m2/s")
print(f"Acc: {a_dev:.3f}m2/s")
print(f"Error: {err:.1f}%")