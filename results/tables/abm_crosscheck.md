## Scenario summary (same 200 points)

|                                        |   points |   median_R |   ci_low |   ci_high |   share_R_gt_1.1 |   share_R_lt_1 |
|:---------------------------------------|---------:|-----------:|---------:|----------:|-----------------:|---------------:|
| ('S1_full', 'ABM')                     |  200.000 |      1.147 |    1.104 |     1.202 |            0.585 |          0.155 |
| ('S1_full', 'cohort')                  |  200.000 |      1.149 |    1.109 |     1.183 |            0.585 |          0.200 |
| ('S0_null', 'ABM')                     |  200.000 |      1.000 |    0.999 |     1.000 |            0.000 |          0.555 |
| ('S0_null', 'cohort')                  |  200.000 |      1.000 |    1.000 |     1.001 |            0.000 |          0.490 |
| ('S2e_all_off', 'ABM')                 |  200.000 |      1.000 |    1.000 |     1.001 |            0.005 |          0.440 |
| ('S2e_all_off', 'cohort')              |  200.000 |      1.000 |    0.999 |     1.000 |            0.005 |          0.520 |
| ('S2a_no_catastrophes', 'ABM')         |  200.000 |      1.053 |    1.044 |     1.069 |            0.275 |          0.130 |
| ('S2a_no_catastrophes', 'cohort')      |  200.000 |      1.053 |    1.040 |     1.062 |            0.255 |          0.150 |
| ('S2b_no_satiation', 'ABM')            |  200.000 |      1.110 |    1.086 |     1.135 |            0.515 |          0.145 |
| ('S2b_no_satiation', 'cohort')         |  200.000 |      1.097 |    1.080 |     1.113 |            0.485 |          0.135 |
| ('S2d_no_predation_effects', 'ABM')    |  200.000 |      1.034 |    1.022 |     1.059 |            0.335 |          0.205 |
| ('S2d_no_predation_effects', 'cohort') |  200.000 |      1.036 |    1.024 |     1.065 |            0.360 |          0.255 |

## S1 agreement, point by point

|                                 |   S1 point-by-point agreement |
|:--------------------------------|------------------------------:|
| points                          |                       200.000 |
| pearson_r_logR                  |                         0.957 |
| spearman_rho_logR               |                         0.965 |
| median_diff_logR (ABM - cohort) |                         0.005 |
| mean_diff_logR                  |                         0.008 |
| same_side_of_1.1                |                         0.940 |
| same_sign                       |                         0.945 |

## Effect kept under each ablation

|                          |   ABM |   cohort |
|:-------------------------|------:|---------:|
| S2a_no_catastrophes      |  0.37 |     0.37 |
| S2b_no_satiation         |  0.76 |     0.67 |
| S2d_no_predation_effects |  0.25 |     0.26 |
| S2e_all_off              |  0.00 |    -0.00 |
