# C2 candidates: failed predictions with evidence

Database student_club. 10 failed predictions of ChatGPT with evidence. Rows are sorted by their text; a result is compared as a set.

## Question 1321 (moderate)

- Question: How many events of the Student_Club did Sacha Harrison attend in 2019?
- Evidence: events attended in 2019 refers to YEAR(event_date) = 2019

Gold SQL:

```sql
SELECT COUNT(T1.event_id) FROM event AS T1 INNER JOIN attendance AS T2 ON T1.event_id = T2.link_to_event INNER JOIN member AS T3 ON T2.link_to_member = T3.member_id WHERE T3.first_name = 'Sacha' AND T3.last_name = 'Harrison' AND SUBSTR(T1.event_date, 1, 4) = '2019'
```

Predicted SQL with evidence:

```sql
SELECT COUNT(*) FROM attendance WHERE link_to_member = 'Sacha Harrison' AND YEAR(event_date) = 2019;
```

- Gold result: 1 rows; first 5: [(13,)]
- Predicted result: error: no such column: event_date

## Question 1350 (moderate)

- Question: What is the status of the event which bought "Post Cards, Posters" on 2019/8/20?
- Evidence: 'Post Cards, Posters' is an expense description; on 2019/8/20 refers to expense_date = '2019-8-20'; status of event refers to event_status

Gold SQL:

```sql
SELECT T1.event_status FROM budget AS T1 INNER JOIN expense AS T2 ON T1.budget_id = T2.link_to_budget WHERE T2.expense_description = 'Post Cards, Posters' AND T2.expense_date = '2019-08-20'
```

Predicted SQL with evidence:

```sql
SELECT status FROM event WHERE event_id = (SELECT link_to_event FROM budget WHERE budget_id = (SELECT link_to_budget FROM expense WHERE expense_id = (SELECT expense_id FROM expense WHERE expense_description = 'Post Cards, Posters' AND expense_date = '2019-8-20')));
```

- Gold result: 1 rows; first 5: [('Closed',)]
- Predicted result: 0 rows; first 5: []

## Question 1391 (simple)

- Question: What is the ratio between students majored in finance and physics?
- Evidence: DIVDE(SUM(major_name = 'Finance'), SUM(major_name = 'Physics'))

Gold SQL:

```sql
SELECT SUM(CASE WHEN major_name = 'Finance' THEN 1 ELSE 0 END) / SUM(CASE WHEN major_name = 'Physics' THEN 1 ELSE 0 END) AS ratio FROM major
```

Predicted SQL with evidence:

```sql
SELECT ROUND(CAST(SUM(major_name = 'Finance') AS FLOAT) / CAST(SUM(major_name = 'Physics') AS FLOAT), 2) FROM member JOIN major ON member.link_to_major = major.major_id;
```

- Gold result: 1 rows; first 5: [(1,)]
- Predicted result: 1 rows; first 5: [(None,)]

## Question 1403 (moderate)

- Question: Indicate the name of the closed event whose cost has exceeded the budget the most.
- Evidence: closed events refers to event_name where status = 'Closed'; exceed the budget the most refers to MIN(remaining) where remaining < 0

Gold SQL:

```sql
SELECT T2.event_name FROM budget AS T1 INNER JOIN event AS T2 ON T2.event_id = T1.link_to_event WHERE T1.event_status = 'Closed' AND T1.remaining < 0 ORDER BY T1.remaining LIMIT 1
```

Predicted SQL with evidence:

```sql
SELECT event_name FROM budget WHERE event_status = 'Closed' AND remaining < 0 AND remaining = (SELECT MIN(remaining) FROM budget WHERE event_status = 'Closed' AND remaining < 0);
```

- Gold result: 1 rows; first 5: [('September Speaker',)]
- Predicted result: error: no such column: event_name

## Question 1442 (simple)

- Question: What is the percentage of the events that went over budget?
- Evidence: went over budget refers to remaining < 0; percentage = DIVIDE(SUM(remaining < 0), COUNT(event_id)) * 100

Gold SQL:

```sql
SELECT CAST(SUM(CASE WHEN remaining < 0 THEN 1 ELSE 0 END) AS REAL) * 100 / COUNT(budget_id) FROM budget
```

Predicted SQL with evidence:

```sql
SELECT ROUND(DIVIDE(SUM(CAST(remaining < 0 AS INTEGER)), COUNT(event_id)) * 100) FROM budget;
```

- Gold result: 1 rows; first 5: [(9.615384615384615,)]
- Predicted result: error: no such column: event_id

## Question 1444 (simple)

- Question: List the expenses that spend more than fifty dollars on average.
- Evidence: expense refers to expense_description; spend more than fifty dollars on average refers to DIVIDE( SUM(cost), COUNT(expense_id) ) > 50

Gold SQL:

```sql
SELECT expense_description FROM expense GROUP BY expense_description HAVING AVG(cost) > 50
```

Predicted SQL with evidence:

```sql
SELECT * FROM expense GROUP BY expense_description HAVING AVG(cost) > 50;
```

- Gold result: 7 rows; first 5: [('Bakery - Donuts, muffins',), ('Club shirts',), ('Pizza',), ('Post Cards, Posters',), ('Posters',)]
- Predicted result: 7 rows; first 5: [('rec017x6R3hQqkLAo', 'Post Cards, Posters', '2019-08-20', 122.06, 'true', 'rec4BLdZHS2Blfp4v', 'recvKTAWAFKkVNnXQ'), ('rec1oMgNFt7Y0G40x', 'Pizza', '2019-09-10', 51.81, 'true', 'recD078PnS3x2doBe', 'recwXIiKoBMjXJsGZ'), ('rec4Zg7WEmfiHXcnC', 'Posters', '2019-10-10', 67.81, 'true', 'rec4BLdZHS2Blfp4v', 'recsI0IzpUuxl2bPh'), ('recPjEDS0hBq1saTk', 'Water, chips, cookies', '2019-11-05', 50.13, 'true', 'rec4BLdZHS2Blfp4v', 'recexNBMuCY9emh6y'), ('recYO5hxM6fIVQ44n', 'Club shirts', '2019-09-18', 295.12, 'true', 'recro8T1MPMwRadVH', 'recRQdaiKCxFAlPCy')]

## Question 1449 (moderate)

- Question: What is the name and major of members who had to spend more than a hundred dollars on an expense?
- Evidence: full name refers to first_name, last_name; major of members refers to major_name; spend more than a hundred dollars on an expense refers to cost > 100

Gold SQL:

```sql
SELECT DISTINCT T1.first_name, T1.last_name, T2.major_name FROM member AS T1 INNER JOIN major AS T2 ON T2.major_id = T1.link_to_major INNER JOIN expense AS T3 ON T1.member_id = T3.link_to_member WHERE T3.cost > 100
```

Predicted SQL with evidence:

```sql
SELECT first_name || ' ' || last_name AS full_name, major_name FROM member JOIN major ON member.link_to_major = major.major_id WHERE member.member_id IN (SELECT link_to_member FROM expense WHERE cost > 100);
```

- Gold result: 2 rows; first 5: [('Elijah', 'Allen', 'Elementary Education'), ('Sacha', 'Harrison', 'Liberal Arts')]
- Predicted result: 2 rows; first 5: [('Elijah Allen', 'Elementary Education'), ('Sacha Harrison', 'Liberal Arts')]

## Question 1453 (moderate)

- Question: List the name of events with less than average parking cost.
- Evidence: name of events refers to event_name; less than average parking cost refers to cost < DIVIDE(SUM(cost), COUNT(event_id)) where category = 'Parking'

Gold SQL:

```sql
SELECT T1.event_name FROM event AS T1 INNER JOIN budget AS T2 ON T1.event_id = T2.link_to_event INNER JOIN expense AS T3 ON T2.budget_id = T3.link_to_budget WHERE T2.category = 'Parking' AND T3.cost < (SELECT AVG(cost) FROM expense)
```

Predicted SQL with evidence:

```sql
SELECT event_name FROM event WHERE category = 'Parking' AND cost < (SELECT AVG(cost) FROM event WHERE category = 'Parking') ORDER BY event_date;
```

- Gold result: 3 rows; first 5: [('November Speaker',), ('October Speaker',), ('September Speaker',)]
- Predicted result: error: no such column: category

## Question 1457 (challenging)

- Question: Give the full name and contact number of members who had to spend more than average on each expense.
- Evidence: full name refers to first_name, last_name; contact number refers to phone; had spent more than average on each expense refers to cost > AVG(cost)

Gold SQL:

```sql
SELECT DISTINCT T3.first_name, T3.last_name, T3.phone FROM expense AS T1 INNER JOIN budget AS T2 ON T1.link_to_budget = T2.budget_id INNER JOIN member AS T3 ON T3.member_id = T1.link_to_member WHERE T1.cost > ( SELECT AVG(T1.cost) FROM expense AS T1 INNER JOIN budget AS T2 ON T1.link_to_budget = T2.budget_id INNER JOIN member AS T3 ON T3.member_id = T1.link_to_member )
```

Predicted SQL with evidence:

```sql
SELECT first_name || ' ' || last_name AS full_name, phone FROM member JOIN expense ON member.member_id = expense.link_to_member WHERE cost > (SELECT AVG(cost) FROM expense) ORDER BY last_name;
```

- Gold result: 3 rows; first 5: [('Elijah', 'Allen', '724-555-5721'), ('Phillip', 'Cullen', '905-555-5035'), ('Sacha', 'Harrison', '840-555-4781')]
- Predicted result: 3 rows; first 5: [('Elijah Allen', '724-555-5721'), ('Phillip Cullen', '905-555-5035'), ('Sacha Harrison', '840-555-4781')]

## Question 1464 (challenging)

- Question: Write the full names of students who received funds on the date of 9/9/2019 and include the amount received.
- Evidence: full name refers to first_name, last_name, amount of funds received refers to amount, received funds on date refers to date_received

Gold SQL:

```sql
SELECT DISTINCT T3.first_name, T3.last_name, T4.amount FROM event AS T1 INNER JOIN attendance AS T2 ON T1.event_id = T2.link_to_event INNER JOIN member AS T3 ON T3.member_id = T2.link_to_member INNER JOIN income AS T4 ON T4.link_to_member = T3.member_id WHERE T4.date_received = '2019-09-09'
```

Predicted SQL with evidence:

```sql
SELECT first_name || ' ' || last_name AS full_name, amount FROM income JOIN member ON income.link_to_member = member.member_id WHERE date_received = '9/9/2019' ORDER BY amount DESC;
```

- Gold result: 2 rows; first 5: [('Carlo', 'Jacobs', 50), ('Sacha', 'Harrison', 50)]
- Predicted result: 0 rows; first 5: []
