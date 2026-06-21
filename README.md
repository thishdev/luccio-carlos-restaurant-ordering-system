# Luccio Carlo's Restaurant Ordering System

This project is a fully in-memory Python CLI application for the HND Unit 19 data structures and algorithms assignment.

## What it demonstrates

- Dictionary / hash map for menu lookup and table bookings
- List for diners and ordered items
- Queue and priority queue for kitchen processing
- Counter for popularity reporting
- Class-based ADT design for the restaurant domain
- Booking validation, billing, tips, credit card charge, and evening reporting

## Running locally

```bash
python3 -m luccio_carlo_restaurant.main
```

## Running tests

```bash
python3 -m unittest luccio_carlo_restaurant.tests
```

## Docker

Build and run with Docker:

```bash
docker compose up --build
```

## Algorithm complexity

- Table booking lookup and validation: `O(1)` using dictionary access.
- Order placement: `O(k)` where `k` is the number of item codes entered by the user.
- Kitchen processing: `O(1)` amortised per dequeue operation.
- Billing: `O(n)` for the diners and ordered items on the table.
- Popularity report: `O(m log m)` for sorting by frequency, where `m` is the number of distinct menu items ordered in the tracked categories.
