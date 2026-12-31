# NHS waiting-list forecasting and prioritisation

In August 2026, 109,936 patients in England had been waiting more than a year for planned hospital care. The health service can pay for extra operating and clinic sessions, but only in a few hospital departments at a time. This project asks one question: **which departments should get them, so that fewer people end up waiting over a year?**

We used 65 months of public NHS data to compare simple rules with machine learning models. Our recommendation is a simple rule that anyone can apply with a sorted table.

## The idea

England is divided into areas, and in each one an Integrated Care Board (ICB) plans and pays for hospital care. We assume that today an ICB sends extra sessions to the departments with the most patients already waiting over a year. We call this *backlog first*.

The problem is that long waits move. Of the departments where long waits grow most over the next three months, only 29% are already among those with the largest backlogs.

The patients who will pass one year within the next three months are already in the queue, at 39 to 52 weeks. So we tested a second rule: **fund the departments with the most patients waiting between 39 and 52 weeks.** We call it the *39-52 week rule*.

We also trained models that use 16 signals per department, such as the size of the queue, the recent trend and the number of patients treated each month.

## What we found

Every method gets the same budget: in each area it can choose 10% of the departments. Three months later we check how much of the growth in long waits happened in the departments it chose. A higher share means the extra sessions went to the right places.

![Share of the growth in long waits found in the chosen departments](images/three_options.png)

- **The 39-52 week rule beats backlog first**, 39.3% against 32.5%. The gain is about 7 points, with a 95% range from 3.9 to 9.6.
- **The best model, a Ridge regression, reaches 46.5%, but we cannot confirm that it beats the rule.** The 95% range of its extra gain goes from -0.4 to 13.5 points, so it includes zero.
- **More complex models did not help.** On the months used to choose the model, two versions of LightGBM scored no better than Ridge.

The results also changed over time. From March 2026 the three methods came close together and the advantage of the model disappeared.

![Share captured month by month](images/month_by_month.png)

## What we recommend

Use the 39-52 week rule now. Keep the Ridge model running in the background, without letting it decide, until there is enough evidence to judge it.

We estimate that, with the same number of extra sessions, about 2,600 fewer patients a year would pass 52 weeks in England than with backlog first. At any one time, about 1,300 fewer people would be waiting over a year, which is 1.2% of the current number.

## Limits

- The effect on patients is an estimate. It assumes, for example, that half of the patients reached are treated before they pass one year.
- Backlog first is our assumption about how ICBs decide today. No ICB took part in the project.
- The test covers 11 months, and the pattern changed in the last three.
- The public data says nothing about clinical urgency or spare capacity, so the list is a starting point for a discussion with each hospital.
- Nothing is deployed. This is an analysis with a design for how it could run every month.

## What is in this repository

| Path | Content |
|---|---|
| [`report/final_report.pdf`](report/final_report.pdf) | The full story in 28 pages, with assumptions and sources |
| [`notebooks/01_exploration.ipynb`](notebooks/01_exploration.ipynb) | What the data shows and why the problem moves |
| [`notebooks/02_modelling.ipynb`](notebooks/02_modelling.ipynb) | Rules, models, tests and final decision |
| [`scripts/`](scripts) | Download the NHS files and build the dataset |
| [`data/`](data) | The dataset, ready to use |
| [`docs/TECHNICAL.md`](docs/TECHNICAL.md) | Method, data columns and how to run the code |

The notebooks are saved with their results, so you can read them on GitHub without running anything.

## Authors

Bilal Soussane and Valentin Blin. Data Analysis course, Universidad Politécnica de Madrid, autumn 2026.

The code is under the [MIT licence](LICENSE). The data comes from [NHS England](https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/) and contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). This project is not affiliated with the NHS.
