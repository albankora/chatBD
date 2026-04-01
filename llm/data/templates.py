"""Question templates grouped by SQL query type."""

TEMPLATES = {
    # ── Basic ─────────────────────────────────────────────────────────────────
    "select_all": [
        "Show me all {table}",
        "List all {table}",
        "Get everything from {table}",
        "Retrieve all records from {table}",
    ],
    "select_columns": [
        "Show me the {col1} and {col2} from {table}",
        "What are the {col1} values in {table}?",
        "List {col1} for all {table}",
        "Give me {col1} and {col2} for every {table}",
    ],

    # ── Filtering ─────────────────────────────────────────────────────────────
    "filter": [
        "Find {table} where {col} is {value}",
        "Show {table} with {col} equal to {value}",
        "Which {table} have {col} = {value}?",
        "Get {table} where {col} matches {value}",
    ],
    "filter_like": [
        "Find {table} where {col} contains {value}",
        "Show {table} where {col} starts with {value}",
        "List {table} where {col} is like {value}",
    ],
    "filter_between": [
        "Show {table} where {col} is between {val1} and {val2}",
        "Find {table} with {col} ranging from {val1} to {val2}",
        "List {table} where {col} is from {val1} to {val2}",
    ],
    "filter_in": [
        "Show {table} where {col} is one of {val1} or {val2}",
        "Find {table} where {col} is in {val1}, {val2}",
        "List {table} where {col} is either {val1} or {val2}",
    ],
    "filter_null": [
        "Show {table} where {col} is missing",
        "Find {table} with no {col}",
        "List {table} where {col} is not set",
        "Which {table} have a null {col}?",
    ],
    "filter_not_null": [
        "Show {table} where {col} is set",
        "Find {table} that have a {col}",
        "List {table} where {col} is not null",
    ],
    "filter_date": [
        "Show {table} created this month",
        "Find {table} where {col} is today",
        "List {table} from the last 7 days",
        "Get {table} where {col} is in the current year",
    ],

    # ── Counting & aggregation ────────────────────────────────────────────────
    "count": [
        "How many {table} are there?",
        "Count all {table}",
        "What is the total number of {table}?",
        "How many records are in {table}?",
    ],
    "count_distinct": [
        "How many unique {col} are in {table}?",
        "Count distinct {col} in {table}",
        "How many different {col} values exist in {table}?",
    ],
    "aggregate": [
        "What is the average {col} in {table}?",
        "What is the maximum {col} in {table}?",
        "What is the minimum {col} in {table}?",
        "Sum of {col} in {table}",
        "What is the total {col} across all {table}?",
    ],

    # ── Ordering & limiting ───────────────────────────────────────────────────
    "order": [
        "Show {table} ordered by {col}",
        "List {table} sorted by {col} descending",
        "Get {table} in order of {col}",
        "Sort {table} by {col} from highest to lowest",
    ],
    "limit": [
        "Show the top {n} {table}",
        "Get the first {n} {table}",
        "List {n} {table}",
        "Show me {n} records from {table}",
    ],
    "order_limit": [
        "Show the top {n} {table} by {col}",
        "Get the {n} {table} with the highest {col}",
        "List the {n} lowest {col} in {table}",
    ],

    # ── Grouping & having ─────────────────────────────────────────────────────
    "group_by": [
        "Count {table} grouped by {col}",
        "How many {table} are there per {col}?",
        "Show the number of {table} for each {col}",
    ],
    "having": [
        "Show {col} groups in {table} with more than {n} records",
        "Find {col} values in {table} that appear more than {n} times",
        "List {col} in {table} where the count exceeds {n}",
    ],

    # ── Distinct ──────────────────────────────────────────────────────────────
    "distinct": [
        "Show unique {col} values in {table}",
        "List distinct {col} from {table}",
        "What are the different {col} in {table}?",
    ],

    # ── Subqueries ────────────────────────────────────────────────────────────
    "subquery_not_in": [
        "Show {table} that have no {to_table}",
        "Find {table} without any {to_table}",
        "List {table} that never had a {to_table}",
    ],
    "subquery_in": [
        "Show {table} that have at least one {to_table}",
        "Find {table} with existing {to_table}",
        "List {table} that appear in {to_table}",
    ],

    # ── Joins ─────────────────────────────────────────────────────────────────
    "join": [
        "Show {from_table} with their {to_table}",
        "List {from_table} and their related {to_table}",
        "Get all {from_table} with {to_table} details",
        "Show me {from_table} joined with {to_table}",
        "Find {from_table} and the {to_table} they belong to",
    ],
    "join_filter": [
        "Show {from_table} with {to_table} where {col} is {value}",
        "Find {from_table} and their {to_table} where {col} = {value}",
        "List {from_table} joined with {to_table} filtered by {col}",
    ],
    "join_count": [
        "How many {to_table} does each {from_table} have?",
        "Count {to_table} per {from_table}",
        "Show the number of {to_table} for each {from_table}",
    ],
    "join_aggregate": [
        "What is the total {col} per {from_table}?",
        "Show average {col} grouped by {from_table}",
        "Sum of {col} for each {from_table}",
    ],
    "left_join": [
        "Show all {from_table} even if they have no {to_table}",
        "List {from_table} including those without {to_table}",
        "Get {from_table} with optional {to_table} details",
    ],
}
