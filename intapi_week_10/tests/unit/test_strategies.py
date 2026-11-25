from intapi.strategies import DueDateStrategy, PriorityStrategy


def test_priority_strategy_orders_high_to_low(sample_tasks):
    result = PriorityStrategy().sort(sample_tasks)
    assert [task.priority.value for task in result] == ["high", "medium", "low"]


def test_due_date_strategy_puts_earliest_first_and_undated_last(sample_tasks):
    result = DueDateStrategy().sort(sample_tasks)
    assert [task.id for task in result] == [2, 1, 3]


def test_strategies_do_not_mutate_input(sample_tasks):
    original_ids = [task.id for task in sample_tasks]
    PriorityStrategy().sort(sample_tasks)
    assert [task.id for task in sample_tasks] == original_ids
