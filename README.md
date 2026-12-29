# How long does oil take to reach UK diesel prices?

**Diesel follows oil up within about three weeks. It follows oil down more slowly, and is still falling after eight.**

![Chart](chart.png)

## What I found

- **The delay:** weekly diesel changes line up best with oil moves from one to two weeks earlier.
- **Rises are passed on faster than falls:** three weeks after the first survey following a $1 move in oil, about 0.63p a litre of a rise had reached diesel, against 0.28p of a fall. The gap is clear for the first three weeks and uncertain after that.
- **After a big jump:** when average weekly oil rose by $3 or more, diesel was higher two weeks later 65% of the time (71 weeks), against 54% across all weeks.
- **2026 set the higher peak:** diesel reached 200.04p a litre, against 199.22p in 2022.

## What it doesn't show

- These are **pump prices**. Firms that buy diesel in bulk usually pay closer to wholesale, so their delay may be shorter.
- Oil is priced in dollars, and I haven't adjusted for the pound.
- 65% is a lean, not a certainty, and the rule was tested on the same data it came from.

## How it works

1. `queries.sql`: SQL summaries of oil and diesel prices
2. `analysis.py`: takes VAT and fuel duty off diesel, matches each Monday's price with the previous week's oil price, then measures how much of an oil move is passed on each week
3. The gap between rises and falls is checked by resampling the data 2,000 times

To run it:

```
pip install -r requirements.txt
python analysis.py
```

## Data

- **Diesel:** [Weekly road fuel prices](https://www.gov.uk/government/statistics/weekly-road-fuel-prices), Department for Energy Security and Net Zero, 2018 to 2026
- **Oil:** Brent spot price, US Energy Information Administration, via [datasets/oil-prices](https://github.com/datasets/oil-prices)

Built by Ethan Logan with AI assistance.
