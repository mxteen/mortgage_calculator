import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt

# ===================== CALCULATIONS =====================

def annuity_payment(principal, annual_rate, months):
    r = annual_rate / 12 / 100
    if r == 0:
        return principal / months
    return principal * (r * (1 + r) ** months) / ((1 + r) ** months - 1)


def differentiated_payments(principal, annual_rate, months):
    r = annual_rate / 12 / 100
    payments = []
    principal_part = principal / months

    for m in range(months):
        interest = (principal - principal_part * m) * r
        payments.append(principal_part + interest)

    return payments


def build_schedule(principal, rate, months, payment_type, extra_monthly=0, lump_sum=0, reduce_type="term"):
    r = rate / 12 / 100
    balance = principal
    schedule = []

    if payment_type == "annuity":
        base_payment = annuity_payment(principal, rate, months)
    else:
        diff_payments = differentiated_payments(principal, rate, months)

    month = 0

    while balance > 0:
        month += 1

        interest = balance * r

        if payment_type == "annuity":
            payment = base_payment
        else:
            payment = diff_payments[min(month-1, len(diff_payments)-1)]

        payment += extra_monthly

        if month % 12 == 0:
            payment += lump_sum

        principal_payment = payment - interest
        balance -= principal_payment

        if balance < 0:
            payment += balance
            balance = 0

        schedule.append((month, payment, interest, principal_payment, balance))

        # banking-like recalculation
        if reduce_type == "payment" and payment_type == "annuity" and balance > 0:
            remaining = months - month
            if remaining > 0:
                base_payment = annuity_payment(balance, rate, remaining)

        if month > 1000:  # safety break
            break

    return schedule


# ===================== BASIC =====================

def calculate_basic():
    try:
        principal = float(entry_principal.get())
        rate = float(entry_rate.get())
        years = float(entry_years.get())
        insurance = float(entry_insurance.get())
        payment_type = payment_type_var.get()

        months = int(years * 12)

        if payment_type == "annuity":
            payment = annuity_payment(principal, rate, months)
            yearly_paid = payment * 12
            total_paid = payment * months
        else:
            payments = differentiated_payments(principal, rate, months)
            yearly_paid = sum(payments[:12])
            total_paid = sum(payments)
            payment = payments[0]

        yearly_with_insurance = yearly_paid + insurance
        overpayment = total_paid - principal
        overpayment_with_insurance = overpayment + insurance * years

        result_basic.set(
            f"Платёж (первый месяц): {payment:,.2f}\n"
            f"Платежи за год: {yearly_paid:,.2f}\n"
            f"С учётом страховки: {yearly_with_insurance:,.2f}\n"
            f"Переплата: {overpayment:,.2f}\n"
            f"Переплата (со страховкой): {overpayment_with_insurance:,.2f}"
        )
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))


# ===================== EARLY =====================

def calculate_early():
    try:
        principal = float(entry_principal.get())
        rate = float(entry_rate.get())
        years = float(entry_years.get())
        insurance = float(entry_insurance.get())
        payment_type = payment_type_var.get()

        extra_monthly = float(entry_extra_monthly.get() or 0)
        lump_sum = float(entry_lump_sum.get() or 0)
        reduce_type = reduce_var.get()

        months = int(years * 12)

        schedule = build_schedule(principal, rate, months, payment_type, extra_monthly, lump_sum, reduce_type)

        total_paid = sum(p[1] for p in schedule)
        final_month = schedule[-1][0]
        years_new = final_month / 12

        overpayment = total_paid - principal
        overpayment_with_insurance = overpayment + insurance * years_new

        result_early.set(
            f"Срок: {years_new:.2f} лет\n"
            f"Переплата: {overpayment:,.2f}\n"
            f"Переплата (со страховкой): {overpayment_with_insurance:,.2f}"
        )

        plot_schedule(schedule)

    except Exception as e:
        messagebox.showerror("Ошибка", str(e))


# ===================== PLOT =====================

def plot_schedule(schedule):
    months = [s[0] for s in schedule]
    balances = [s[4] for s in schedule]
    interests = [s[2] for s in schedule]
    principal_parts = [s[3] for s in schedule]

    fig, ax1 = plt.subplots()

    # Основная ось (баланс)
    ax1.plot(months, balances, label="Остаток долга")
    ax1.set_xlabel("Месяц")
    ax1.set_ylabel("Остаток долга")

    # Вторая ось (платежи)
    ax2 = ax1.twinx()
    ax2.plot(months, interests, linestyle='--', label="Проценты")
    ax2.plot(months, principal_parts, linestyle=':', label="Тело кредита")
    ax2.set_ylabel("Платежи")

    # Объединённая легенда
    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax2.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2)

    plt.title("График кредита (корректный масштаб)")
    plt.grid(True)
    plt.show()


# ===================== GUI =====================

root = tk.Tk()
root.title("Ипотечный калькулятор")
root.geometry("520x720")

frame = ttk.Frame(root, padding=10)
frame.pack(fill="both", expand=True)

# Inputs

ttk.Label(frame, text="Сумма кредита").pack()
entry_principal = ttk.Entry(frame)
entry_principal.pack()

ttk.Label(frame, text="Процентная ставка (%)").pack()
entry_rate = ttk.Entry(frame)
entry_rate.pack()

ttk.Label(frame, text="Срок (лет)").pack()
entry_years = ttk.Entry(frame)
entry_years.pack()

ttk.Label(frame, text="Годовая страховка").pack()
entry_insurance = ttk.Entry(frame)
entry_insurance.pack()

# Payment type

ttk.Label(frame, text="Тип платежа").pack()
payment_type_var = tk.StringVar(value="annuity")
ttk.Radiobutton(frame, text="Аннуитетный", variable=payment_type_var, value="annuity").pack()
ttk.Radiobutton(frame, text="Дифференцированный", variable=payment_type_var, value="diff").pack()

# Basic

ttk.Button(frame, text="Рассчитать", command=calculate_basic).pack(pady=10)
result_basic = tk.StringVar()
ttk.Label(frame, textvariable=result_basic, justify="left").pack()

# Early

ttk.Label(frame, text="\nДосрочное погашение", font=("Arial", 12, "bold")).pack()

ttk.Label(frame, text="Доп. ежемесячный платёж").pack()
entry_extra_monthly = ttk.Entry(frame)
entry_extra_monthly.pack()

ttk.Label(frame, text="Разовый платёж в год").pack()
entry_lump_sum = ttk.Entry(frame)
entry_lump_sum.pack()

reduce_var = tk.StringVar(value="term")
ttk.Radiobutton(frame, text="Уменьшение срока", variable=reduce_var, value="term").pack()
ttk.Radiobutton(frame, text="Уменьшение платежа", variable=reduce_var, value="payment").pack()

ttk.Button(frame, text="Рассчитать досрочное погашение", command=calculate_early).pack(pady=10)

result_early = tk.StringVar()
ttk.Label(frame, textvariable=result_early, justify="left").pack()

root.mainloop()
