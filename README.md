In 2019 about 34 packs of cigarettes were sold for every person in the United States, children included. In 1978 it was about 134. This dataset gives packs sold per person, the average price of a pack and the federal and state tax on it, for every state and Washington, DC, each year from 1970 to 2019.

This is a frozen snapshot. The source, a table published by the US Centers for Disease Control and Prevention (CDC), stops at 2019, and its figures were last changed in March 2021. We found no statement from the CDC about why.

## What stands out

- **Sales per person fell by three quarters.** They went from about 134 packs in 1978 to 34 in 2019, and fell in almost every year in between. They fell in every state between 1970 and 2019.
- **The drop ranges widely.** Sales per person were down about 95% in Washington, DC, and 90% in New York. West Virginia's fell by only about a third.
- **New Hampshire sells the most.** It sold 78 packs per person in 2019, against 12 in New York. People cross state lines to buy, so that isn't how much people there smoke. New Hampshire's tax was $1.78 a pack, about half of the $3.51 in Massachusetts next door.
- **A pack costs far more than it did.** The average price went from 39 cents in 1970 to $6.76 in 2019. After inflation that is still about 2.7 times as much.
- **Tax is a smaller part of the price than in 1970.** It made up 48% of the price then, 21% in 1999 and 38% in 2019.

## Data

### data/us-cigarette-sales.csv

One row per state and year, with packs sold per person, price, taxes, state tax revenue and population. The rows with `state_code` `US` are the whole country.

The CDC table has no national figure, so we worked it out from the states. Packs per person is weighted by each state's population. Price and tax are weighted by the packs sold in each state.

## Caveats

- **Packs sold are not packs smoked.** A pack counts in the state where its tax was paid, wherever the buyer lives. The [CDC reported](https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6112a1.htm) that New Hampshire cut its tax in 2011 to attract customers from nearby states with higher taxes. Packs sold without state tax, such as some reservation or online sales, aren't counted. Packs taxed in one state and smuggled into another count in the first.
- **"Per person" means everyone.** The figures divide by the whole population, not by adults or smokers.
- **The dates in a row differ.** Sales, state tax and revenue are for the fiscal year ending 30 June. Prices, and federal and state tax together, are for 1 November. So a tax rise in July shows up in the price before it shows up in sales.
- **A tax rise and a fall in sales in the same year don't prove that one caused the other.** Smokers may also have bought elsewhere, or stocked up earlier.
- **Prices are in dollars of the time,** except in `price_2019_usd`. They leave out sales tax. The tax columns leave out city and county taxes, such as [New York City's $1.50 a pack](https://www.cdc.gov/mmwr/preview/mmwrhtml/mm5819a2.htm) in 2009. New York's prices do include that city tax in at least some years, so tax was a bigger part of the price there than our figure says.
- **Price before and after 1990 may not match exactly.** The CDC takes prices from one table in the source book up to 1989 and from another since. [Later editions](https://ncdor.gov/documents/reports/table7-2/open) say the average includes generic brands. We couldn't confirm that for the years before 1990.
- **A few of the source's tax figures look wrong.** For Hawaii in 2009, the federal and state tax together ($2.39) is less than the two added up, and it is probably $3.61. For North Carolina in 2006 to 2008 it is $0.69 where $0.74 fits the state's tax at the time. We kept the source's figures, so the tax share for those four rows is too low.
- **National sales before 1983 are uncertain.** The source book's [own national figures](https://ncdor.gov/documents/reports/table9-2016/open) are up to 9% higher than ours for 1970 to 1982: 127 packs in 1970, and a peak of 145 in 1976. From 1983 to 2015, the last year we could compare, the two agree to within one pack.

## Source and licence

Source: CDC, [The Tax Burden on Tobacco, 1970–2019](https://data.cdc.gov/Policy/The-Tax-Burden-on-Tobacco-1970-2019/7nwe-3aj9), retrieved 23 December 2026. The figures come from a yearly book of the same name, now compiled by Orzechowski and Walker, a private consulting firm. The cigarette industry's Tobacco Institute published it from 1982 to 1998, and the Tobacco Tax Council before that. The CDC's [methods file](https://data.cdc.gov/d/fip8-rcng) explains each measure. Populations are Census Bureau estimates from the [Bureau of Economic Analysis](https://apps.bea.gov/regional/downloadzip.htm). Inflation is the Bureau of Labor Statistics' [consumer price index](https://fred.stlouisfed.org/series/CPIAUCNS), November of each year. Federal tax rates are from the [Alcohol and Tobacco Tax and Trade Bureau](https://www.ttb.gov/tax-audit/historical-tax-rates) and, from 2009, [federal law](https://www.law.cornell.edu/uscode/text/26/5701).

Licence: the CDC's page for this table states "Open Data Commons Attribution License" and links to [version 1.0](http://opendatacommons.org/licenses/by/1.0/). Credit the CDC and Orzechowski and Walker. We added the national rows, the federal tax and the inflation-adjusted price. We also worked out tax as a share of the price again, because five of the source's shares are clearly misprints. Neither body has checked this version.

## Upkeep

Frozen: 2019 is the last year, and there is no refresh job. If the CDC adds years, extend `YEARS` in `scripts/fetch.py` and `scripts/build.py` and run both (Python 3, standard library only, no key).
