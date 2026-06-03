# test_v3.py

import data_api__v3__gsheets as api

print(api.get_next_item())

api.submit_result(
    item_id=114514,
    opt_empty=True,
)

print(api.get_progress())