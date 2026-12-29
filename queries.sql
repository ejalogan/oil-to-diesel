-- Tables: oil (date, year, price)            Brent, US dollars a barrel, daily
--         fuel (date, year, petrol, diesel)  UK pump prices, pence a litre, weekly

-- 1. Highest oil price in 2026
select max(price)
from oil
where year = 2026;

-- 2. Average diesel price in each year
select year, avg(diesel)
from fuel
group by year;

-- 3. Highest diesel price in each year
select year, max(diesel)
from fuel
group by year;

-- 4. Lowest diesel price in 2020
select min(diesel)
from fuel
where year = 2020;
