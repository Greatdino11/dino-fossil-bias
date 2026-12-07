## Point-level medians by counting unit and shared site fate (rho)

|                                             |   points |   median |   ci_low |   ci_high |   share_gt_1.1 |   share_lt_1 |
|:--------------------------------------------|---------:|---------:|---------:|----------:|---------------:|-------------:|
| (0.0, 'all sigma', 'specimens per death')   | 5000.000 |    1.118 |    1.113 |     1.124 |          0.549 |        0.167 |
| (0.0, 'all sigma', 'total specimens')       | 5000.000 |    1.263 |    1.253 |     1.272 |          0.741 |        0.150 |
| (0.0, 'all sigma', 'sites per death')       | 5000.000 |    1.064 |    1.060 |     1.069 |          0.401 |        0.265 |
| (0.0, 'all sigma', 'total sites')           | 5000.000 |    1.188 |    1.181 |     1.196 |          0.656 |        0.195 |
| (0.0, 'sigma 0–0.4', 'specimens per death') | 2206.000 |    1.157 |    1.150 |     1.168 |          0.651 |        0.075 |
| (0.0, 'sigma 0–0.4', 'total specimens')     | 2206.000 |    1.310 |    1.298 |     1.324 |          0.809 |        0.106 |
| (0.0, 'sigma 0–0.4', 'sites per death')     | 2206.000 |    1.094 |    1.086 |     1.100 |          0.480 |        0.154 |
| (0.0, 'sigma 0–0.4', 'total sites')         | 2206.000 |    1.222 |    1.214 |     1.234 |          0.726 |        0.138 |
| (0.5, 'all sigma', 'specimens per death')   | 5000.000 |    1.590 |    1.556 |     1.624 |          0.857 |        0.042 |
| (0.5, 'all sigma', 'total specimens')       | 5000.000 |    1.761 |    1.724 |     1.793 |          0.891 |        0.070 |
| (0.5, 'all sigma', 'sites per death')       | 5000.000 |    0.939 |    0.934 |     0.945 |          0.108 |        0.690 |
| (0.5, 'all sigma', 'total sites')           | 5000.000 |    1.014 |    1.008 |     1.022 |          0.348 |        0.472 |
| (0.5, 'sigma 0–0.4', 'specimens per death') | 2206.000 |    1.705 |    1.650 |     1.762 |          0.892 |        0.020 |
| (0.5, 'sigma 0–0.4', 'total specimens')     | 2206.000 |    1.889 |    1.815 |     1.960 |          0.914 |        0.057 |
| (0.5, 'sigma 0–0.4', 'sites per death')     | 2206.000 |    0.950 |    0.943 |     0.957 |          0.107 |        0.677 |
| (0.5, 'sigma 0–0.4', 'total sites')         | 2206.000 |    1.026 |    1.017 |     1.039 |          0.364 |        0.448 |
| (1.0, 'all sigma', 'specimens per death')   | 5000.000 |    1.883 |    1.832 |     1.936 |          0.892 |        0.029 |
| (1.0, 'all sigma', 'total specimens')       | 5000.000 |    2.080 |    2.022 |     2.141 |          0.914 |        0.054 |
| (1.0, 'all sigma', 'sites per death')       | 5000.000 |    0.894 |    0.887 |     0.900 |          0.068 |        0.783 |
| (1.0, 'all sigma', 'total sites')           | 5000.000 |    0.962 |    0.953 |     0.970 |          0.273 |        0.563 |
| (1.0, 'sigma 0–0.4', 'specimens per death') | 2206.000 |    2.022 |    1.938 |     2.159 |          0.919 |        0.013 |
| (1.0, 'sigma 0–0.4', 'total specimens')     | 2206.000 |    2.256 |    2.140 |     2.353 |          0.934 |        0.044 |
| (1.0, 'sigma 0–0.4', 'sites per death')     | 2206.000 |    0.900 |    0.893 |     0.908 |          0.067 |        0.778 |
| (1.0, 'sigma 0–0.4', 'total sites')         | 2206.000 |    0.972 |    0.960 |     0.985 |          0.283 |        0.547 |

## Paired change from rho = 0 (mean change in log ratio)

|   rho | metric              |   mean_dlog |   ci_low |   ci_high |
|------:|:--------------------|------------:|---------:|----------:|
| 0.500 | specimens per death |       0.579 |    0.560 |     0.596 |
| 0.500 | total specimens     |       0.579 |    0.560 |     0.596 |
| 0.500 | sites per death     |      -0.230 |   -0.237 |    -0.222 |
| 0.500 | total sites         |      -0.230 |   -0.237 |    -0.222 |
| 1.000 | specimens per death |       0.783 |    0.760 |     0.804 |
| 1.000 | total specimens     |       0.783 |    0.760 |     0.804 |
| 1.000 | sites per death     |      -0.310 |   -0.321 |    -0.300 |
| 1.000 | total sites         |      -0.310 |   -0.321 |    -0.300 |

## Agent-based confirmation (same 200 points)

|   rho | metric              |   points |   ABM_median |   cohort_median |   pearson_r |
|------:|:--------------------|---------:|-------------:|----------------:|------------:|
| 0.000 | specimens per death |      200 |        1.147 |           1.149 |       0.957 |
| 0.000 | total specimens     |      200 |        1.362 |           1.305 |       0.947 |
| 0.000 | sites per death     |      200 |        1.065 |           1.060 |       0.918 |
| 0.000 | total sites         |      200 |        1.227 |           1.186 |       0.928 |
| 1.000 | specimens per death |      200 |        2.068 |           1.933 |       0.990 |
| 1.000 | total specimens     |      200 |        2.390 |           2.161 |       0.984 |
| 1.000 | sites per death     |      200 |        0.873 |           0.877 |       0.947 |
| 1.000 | total sites         |      200 |        0.944 |           0.936 |       0.952 |
