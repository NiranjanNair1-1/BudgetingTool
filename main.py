import data_manager
import expenses
import reports


# Show saved months, then ask which month to open or create.
def choose_file():
    print("\nSAVED MONTHS")
    months = data_manager.saved_months()
    for month in months:
        label = data_manager.month_name(month)
        print(label)
    month = data_manager.choose_month()
    return month
