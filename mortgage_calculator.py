import tkinter as tk
from tkinter import ttk, messagebox
import math

# ===================== CALCULATION LOGIC =====================

def annuity_payment(principal, annual_rate, months):
    r = annual_rate / 12 / 100
    if r == 0:
        return principal / months
    return principal * (r * (1 + r) ** months) / ((1 + r) ** months - 1)


def calculate_basic():
    try:
        principal = float(entry_principal.get())
        rate = float(entry_rate.get())
        years = float(entry_years.get())
        insurance = float(entry_insurance.get())

        months = int(years * 12)
        payment = annuity_payment(principal, rate, months)

        total_paid = payment * months
        yearly_paid = payment * 12
        yearly_with_insurance = yearly_paid + insurance

        overpayment = total_paid - principal
        total_insurance = insurance * years
        overpayment_with_insurance = overpayment + total_insurance

        result_basic.set(
            f"Ежемесячный платёж: {payment:,.2f}\n"
            f"Платежи за год: {yearly_paid:,.2f}\n"
            f"Платежи за год (со страховкой): {yearly_with_insurance:,.2f}\n"
            f"Переплата: {overpayment:,.2f}\n"
            f"Переплата (со страховкой): {overpayment_with_insurance:,.2f}"
        )
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))


# ===================== EARLY REPAYMENT =====================

def calculate_early():
    try:
        principal = float(entry_principal.get())
        rate = float(entry_rate.get())
        years = float(entry_years.get())
        insurance = float(entry_insurance.get())

        extra_monthly = float(entry_extra_monthly.get())
        lump_sum = float(entry_lump_sum.get())

        reduce_type = reduce_var.get()

        r = rate / 12 / 100
        months = int(years * 12)
        base_payment = annuity_payment(principal, rate, months)

        balance = principal
        total_paid = 0
        month = 0

        while balance > 0:
            month += 1

            interest = balance * r
            payment = base_payment + extra_monthly

            if month % 12 == 0:
                payment += lump_sum

            principal_payment = payment - interest
            balance -= principal_payment

            if balance < 0:
                payment += balance
                balance = 0

            total_paid += payment

            if reduce_type == "payment" and balance > 0:
                remaining_months = months - month
                if remaining_months > 0:
                    base_payment = annuity_payment(balance, rate, remaining_months)

        new_years = month / 12
        overpayment = total_paid - principal
        total_insurance = insurance * new_years
        overpayment_with_insurance = overpayment + total_insurance

        result_early.set(
            f"Срок кредита: {new_years:.2f} лет\n"
            f"Переплата: {overpayment:,.2f}\n"
            f"Переплата (со страховкой): {overpayment_with_insurance:,.2f}"
        )
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))


# ===================== GUI =====================

root = tk.Tk()
root.title("Ипотечный калькулятор")
root.geometry("500x650")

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

# Basic calculation

ttk.Button(frame, text="Рассчитать", command=calculate_basic).pack(pady=10)

result_basic = tk.StringVar()
ttk.Label(frame, textvariable=result_basic, justify="left").pack()

# Early repayment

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
