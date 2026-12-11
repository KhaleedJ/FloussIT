# Budget manager (FloussIT)
# Team: Khaled Jiouchi and Ange Hien
# Installation (only once): pip install customtkinter pillow


import json
import os
from datetime import date
import tkinter as tk
from tkinter import ttk, simpledialog
import customtkinter as ctk
from PIL import Image

# ========== 1. COLORS ==========
ORANGE="#FE7D02"
ORANGE_DARK="#D96A00"
GREEN="#04842C"
GREEN_DARK="#036B24"
RED="#DD020B"
RED_DARK="#B00209"
TEXT_COLOR="#464647"
GRAY="#E9ECEF"
GRAY_DARK="#D5D9DE"
BACKGROUND="#F5F6F8"
WHITE="#FFFFFF"

# ========== 2. SETTINGS AND DATA ==========
FOLDER=os.path.dirname(os.path.abspath(__file__))+"/"   # the folder where this file is
LOGO_FILE=FOLDER+"floussitnobg.png"
DATA_FILE=FOLDER+"data.json"
FCFA_RATE=196.3   # 1 TND = 196.3 FCFA (early December 2026)

# names shown on screen for the two transaction types
TYPE_LABELS={"income":"Revenu","expense":"Dépense"}
TYPE_FROM_LABEL={"Revenu":"income","Dépense":"expense"}

accounts={}
transactions={}
budgets={}
categories={}
current_user=""   # the logged-in account

# ========== 3. FILE AND CALCULATIONS ==========
def save_data():
    data={"accounts":accounts,"transactions":transactions,
             "budgets":budgets,"categories":categories}
    with open(DATA_FILE,"w",encoding="utf-8") as file:
        json.dump(data,file,ensure_ascii=False)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE,"r",encoding="utf-8") as file:
            data=json.load(file)
        accounts.update(data["accounts"])
        transactions.update(data["transactions"])
        budgets.update(data["budgets"])
        categories.update(data.get("categories",{}))

def read_amount(text):
    # returns a positive number, otherwise None
    try:
        number=float(text.replace(",","."))
    except ValueError:
        return None
    if 0<number<float("inf"):
        return number
    return None

def total(transaction_type,month=""):
    # total of incomes or expenses (for one month if given)
    total_amount=0
    for transaction in transactions[current_user]:
        if transaction["type"]==transaction_type and transaction["date"].startswith(month):
            total_amount=total_amount+transaction["amount"]
    return total_amount

def totals_by_category():
    totals={}
    for transaction in transactions[current_user]:
        if transaction["type"]=="expense":
            category=transaction["category"]
            totals[category]=totals.get(category,0)+transaction["amount"]
    return totals

def my_categories(transaction_type):
    if current_user not in categories:
        categories[current_user]={
            "income":["Salaire","Bourse","Aide familiale","Autre"],
            "expense":["Repas","Transport","Logement","Études","Loisirs","Autre"]}
        for transaction in transactions[current_user]:   # categories already used
            if transaction["category"] not in categories[current_user][transaction["type"]]:
                categories[current_user][transaction["type"]].append(transaction["category"])
    return categories[current_user][transaction_type]

# ========== 4. WINDOW ==========
ctk.deactivate_automatic_dpi_awareness()   # same size everywhere on Windows
ctk.set_appearance_mode("light")
window=ctk.CTk()
window.title("FloussIT")
window.geometry("1000x660")
window.minsize(1000,660)
window.configure(fg_color=BACKGROUND)

# style of the history table
style=ttk.Style()
style.theme_use("clam")
style.configure("Treeview",rowheight=32,font=("Segoe UI",10),borderwidth=0)
style.configure("Treeview.Heading",font=("Segoe UI",10,"bold"),
    background=GRAY,foreground=TEXT_COLOR,relief="flat",padding=8)
style.map("Treeview",background=[("selected",ORANGE)],
    foreground=[("selected",WHITE)])

# ========== 5. SMALL DRAWING FUNCTIONS ==========
def make_label(parent,text,size=13,bold=False,color=TEXT_COLOR):
    return ctk.CTkLabel(parent,text=text,text_color=color,
        font=("Segoe UI",size,"bold" if bold else "normal"))

def make_button(parent,text,action,color=ORANGE,hover_color=ORANGE_DARK,
           width=280,text_color=WHITE):
    return ctk.CTkButton(parent,text=text,command=action,fg_color=color,
        hover_color=hover_color,text_color=text_color,width=width,height=40,
        corner_radius=10,font=("Segoe UI",13,"bold"))

def make_entry(parent,hint,mask=""):
    return ctk.CTkEntry(parent,placeholder_text=hint,show=mask,width=280,
        height=40,corner_radius=10,border_color=GRAY_DARK,fg_color=WHITE,
        text_color=TEXT_COLOR)

def make_card(parent):
    return ctk.CTkFrame(parent,fg_color=WHITE,corner_radius=14,
        border_width=1,border_color=GRAY)

def make_logo(parent,width):
    # shows the logo (or the name if the image is not found)
    if os.path.exists(LOGO_FILE):
        image=Image.open(LOGO_FILE)
        height=int(width*image.height/image.width)
        photo=ctk.CTkImage(image,size=(width,height))
        return ctk.CTkLabel(parent,image=photo,text="")
    return make_label(parent,"FloussIT",28,True,ORANGE)

def show_error(text):
    message.configure(text=text,text_color=RED)

def show_success(text):
    message.configure(text=text,text_color=GREEN)

def clear_window():
    for widget in window.winfo_children():
        widget.destroy()

# ========== 6. LOGIN AND ACCOUNTS ==========
def account_page(title):
    # card in the center of the screen, with the logo
    global message
    clear_window()
    box=make_card(window)
    box.place(relx=0.5,rely=0.5,anchor="center")
    make_logo(box,170).pack(padx=60,pady=(24,8))
    make_label(box,title,20,True).pack(pady=(0,10))
    name=make_entry(box,"Nom d'utilisateur")
    name.pack(pady=6)
    password=make_entry(box,"Mot de passe","*")
    password.pack(pady=6)
    message=make_label(box,"",12,True)
    return box,name,password

def login_page():
    box,name,password=account_page("Connexion")
    make_button(box,"Se connecter",lambda: log_in(name.get(),password.get()),
        GREEN,GREEN_DARK).pack(pady=(10,6))
    make_button(box,"Créer un compte",signup_page).pack()
    message.pack(pady=(6,16))

def signup_page():
    box,name,password=account_page("Créer un compte")
    make_button(box,"Valider",lambda: create_account(name.get(),password.get()),
        GREEN,GREEN_DARK).pack(pady=(10,6))
    make_button(box,"Annuler",login_page,GRAY,GRAY_DARK,
        text_color=TEXT_COLOR).pack()
    message.pack(pady=(6,16))

def create_account(name,password):
    if name=="" or password=="":
        show_error("Remplissez les 2 cases")
    elif name in accounts:
        show_error("Ce nom existe déjà")
    else:
        accounts[name]=password
        transactions[name]=[]
        save_data()
        login_page()
        show_success("Compte créé ! Connectez-vous")

def log_in(name,password):
    global current_user
    if name not in accounts or accounts[name]!=password:
        show_error("Nom ou mot de passe incorrect")
    else:
        current_user=name
        dashboard_page()

def log_out():
    global current_user
    current_user=""
    login_page()

def delete_account():
    password=simpledialog.askstring("Supprimer mon compte",
        "Tout sera effacé. Tapez votre mot de passe :",show="*")
    if password is None:
        return
    if password!=accounts[current_user]:
        show_error("Mot de passe incorrect")
        return
    del accounts[current_user]
    transactions.pop(current_user,None)
    budgets.pop(current_user,None)
    categories.pop(current_user,None)
    save_data()
    log_out()
    show_success("Compte supprimé")

# ========== 7. SIDEBAR ==========
def new_page(title):
    # bar on the left (logo always visible) + area on the right
    global message
    clear_window()
    sidebar=ctk.CTkFrame(window,width=220,fg_color=WHITE,corner_radius=0)
    sidebar.pack(side="left",fill="y")
    sidebar.pack_propagate(False)
    make_logo(sidebar,160).pack(pady=(20,18))
    menu=[("Tableau de bord",dashboard_page,"Tableau de bord"),
          ("Historique",history_page,"Historique"),
          ("Catégories",categories_page,"Catégories"),
          ("Statistiques",statistics_page,"Statistiques"),
          ("Budget",budget_page,"Budget mensuel"),
          ("Convertisseur",converter_page,"Convertisseur")]
    for name,action,page in menu:
        is_active=(page==title) or (title.startswith("Bonjour") and page=="Tableau de bord")
        menu_button=make_button(sidebar,name,action,ORANGE if is_active else WHITE,
            ORANGE_DARK if is_active else GRAY,190,WHITE if is_active else TEXT_COLOR)
        menu_button.configure(anchor="w")
        menu_button.pack(pady=2)
    make_button(sidebar,"Supprimer mon compte",delete_account,WHITE,"#FDECEC",
        190,RED).pack(side="bottom",pady=(2,14))
    make_button(sidebar,"Déconnexion",log_out,GRAY,GRAY_DARK,190,
        TEXT_COLOR).pack(side="bottom",pady=2)

    content_area=ctk.CTkFrame(window,fg_color=BACKGROUND)
    content_area.pack(side="left",fill="both",expand=True,padx=24,pady=18)
    header=ctk.CTkFrame(content_area,fg_color="transparent")
    header.pack(fill="x",pady=(0,12))
    make_label(header,title,22,True).pack(side="left")
    message=make_label(content_area,"",12,True)
    message.pack(side="bottom")
    return content_area,header

# ========== 8. DONUT CHART ==========
def draw_donut(parent,size):
    # donut of expenses by category, with its legend
    frame=ctk.CTkFrame(parent,fg_color="transparent")
    canvas=tk.Canvas(frame,width=size,height=size,bg=WHITE,highlightthickness=0)
    canvas.pack(side="left",padx=(0,20))
    slices=sorted(totals_by_category().items(),key=lambda part: part[1],reverse=True)
    if len(slices)==0:
        canvas.create_oval(5,5,size-5,size-5,fill=GRAY,outline="")
        make_label(frame,"Aucune dépense pour le moment").pack(side="left")
        return frame
    if len(slices)>6:   # small categories are grouped together
        others_total=sum(value for name,value in slices[5:])
        slices=slices[:5]+[("Autres catégories",others_total)]
    grand_total=sum(value for name,value in slices)
    colors=[ORANGE,GREEN,RED,TEXT_COLOR,"#FFB866","#9AA0A8"]
    legend=ctk.CTkFrame(frame,fg_color="transparent")
    legend.pack(side="left")
    start_angle=90
    for i in range(len(slices)):
        name,value=slices[i]
        angle=value/grand_total*360
        if len(slices)==1:
            canvas.create_oval(5,5,size-5,size-5,fill=colors[i],outline="")
        else:
            canvas.create_arc(5,5,size-5,size-5,start=start_angle,extent=-angle,
                fill=colors[i],outline=WHITE)
        start_angle=start_angle-angle
        legend_row=ctk.CTkFrame(legend,fg_color="transparent")
        legend_row.pack(anchor="w")
        ctk.CTkFrame(legend_row,width=12,height=12,corner_radius=3,
            fg_color=colors[i]).pack(side="left",padx=(0,8))
        make_label(legend_row,name+" : "+format(value,".3f")+" TND ("
            +str(round(value/grand_total*100))+"%)",12).pack(side="left")
    # the hole in the middle
    canvas.create_oval(size*0.22,size*0.22,size*0.78,size*0.78,
        fill=WHITE,outline="")
    return frame

# ========== 9. TABLE ==========
def make_table(parent,rows,height):
    frame=ctk.CTkFrame(parent,fg_color="transparent")
    columns=("date","type","category","amount","detail")
    table=ttk.Treeview(frame,columns=columns,show="headings",height=height)
    for column,title,width in zip(columns,
            ["Date","Type","Catégorie","Montant (TND)","Détail"],
            [90,80,120,120,220]):
        table.heading(column,text=title)
        table.column(column,width=width,anchor="w" if column=="detail" else "center")
    table.tag_configure("income",foreground=GREEN,background="#EAF6EC")
    table.tag_configure("expense",foreground=RED,background="#FDECEC")
    for transaction in rows:
        sign="+" if transaction["type"]=="income" else "-"
        table.insert("","end",tags=(transaction["type"],),values=(transaction["date"],
            TYPE_LABELS[transaction["type"]],transaction["category"],
            sign+format(transaction["amount"],".3f"),transaction.get("detail","")))
    scrollbar=ctk.CTkScrollbar(frame,command=table.yview,height=100)
    table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right",fill="y")
    table.pack(side="left",fill="both",expand=True)
    return frame

# ========== 10. DASHBOARD ==========
def stat_card(parent,title,value,color):
    box=make_card(parent)
    box.pack(side="left",fill="x",expand=True,padx=5)
    make_label(box,title,12).pack(anchor="w",padx=16,pady=(10,0))
    make_label(box,value,20,True,color).pack(anchor="w",padx=16,pady=(0,10))

def dashboard_page():
    content_area,header=new_page("Bonjour "+current_user)
    make_button(header,"+ Dépense",lambda: transaction_page("expense"),
        RED,RED_DARK,130).pack(side="right")
    make_button(header,"+ Revenu",lambda: transaction_page("income"),
        GREEN,GREEN_DARK,130).pack(side="right",padx=8)

    income_total=total("income")
    expense_total=total("expense")
    balance=income_total-expense_total
    row=ctk.CTkFrame(content_area,fg_color="transparent")
    row.pack(fill="x")
    stat_card(row,"Solde",format(balance,".3f")+" TND",
        RED if balance<0 else TEXT_COLOR)
    stat_card(row,"Revenus","+"+format(income_total,".3f")+" TND",GREEN)
    stat_card(row,"Dépenses","-"+format(expense_total,".3f")+" TND",RED)

    middle_card=make_card(content_area)
    middle_card.pack(fill="x",padx=5,pady=12)
    draw_donut(middle_card,110).pack(anchor="w",padx=18,pady=12)

    box=make_card(content_area)
    box.pack(fill="x",padx=5)
    make_label(box,"Budget du mois",13,True).pack(anchor="w",padx=16,pady=(8,0))
    if current_user in budgets:
        month_spent=total("expense",str(date.today())[:7])
        remaining=budgets[current_user]-month_spent
        progress_bar=ctk.CTkProgressBar(box,height=10,fg_color=GRAY,
            progress_color=RED if remaining<0 else GREEN)
        progress_bar.set(min(month_spent/budgets[current_user],1))
        progress_bar.pack(fill="x",padx=16,pady=4)
        if remaining<0:
            make_label(box,"Budget dépassé de "+format(-remaining,".3f")+" TND",
                12,True,RED).pack(anchor="w",padx=16,pady=(0,6))
        else:
            make_label(box,"Il reste "+format(remaining,".3f")+" TND",
                12).pack(anchor="w",padx=16,pady=(0,6))
    else:
        make_label(box,"Aucun budget défini",12).pack(anchor="w",padx=16,pady=(0,8))

    make_label(content_area,"Dernières opérations",14,True).pack(anchor="w",padx=5,pady=(10,4))
    latest=list(reversed(transactions[current_user]))[:3]
    make_table(content_area,latest,3).pack(fill="x",padx=5)

# ========== 11. ADDING AN INCOME OR AN EXPENSE ==========
def transaction_page(transaction_type):
    title="Ajouter un revenu" if transaction_type=="income" else "Ajouter une dépense"
    content_area,header=new_page(title)
    box=make_card(content_area)
    box.pack(pady=10,ipadx=40,ipady=10)
    make_label(box,"Montant (TND)",13,True).pack(pady=(16,4))
    amount_entry=make_entry(box,"ex : 12,500")
    amount_entry.pack()
    make_label(box,"Catégorie",13,True).pack(pady=(12,4))
    category_menu=ctk.CTkComboBox(box,values=my_categories(transaction_type),state="readonly",
        width=280,height=40,corner_radius=10,border_color=GRAY_DARK,
        button_color=ORANGE,button_hover_color=ORANGE_DARK)
    category_menu.set("")
    category_menu.pack()
    make_button(box,"Gérer les catégories",lambda: categories_page(transaction_type),
        GRAY,GRAY_DARK,text_color=TEXT_COLOR).pack(pady=(8,0))
    make_label(box,"Détail (facultatif)",13,True).pack(pady=(12,4))
    detail_entry=make_entry(box,"ex : déjeuner au campus")
    detail_entry.pack()

    def submit():
        amount=read_amount(amount_entry.get())
        if amount is None:
            show_error("Écrivez un montant positif")
        elif category_menu.get()=="":
            show_error("Choisissez une catégorie")
        else:
            transactions[current_user].append({"type":transaction_type,"amount":amount,
                "category":category_menu.get(),"detail":detail_entry.get().strip(),
                "date":str(date.today())})
            save_data()
            dashboard_page()
            show_success("Opération ajoutée")

    color,hover_color=(GREEN,GREEN_DARK) if transaction_type=="income" else (RED,RED_DARK)
    make_button(box,"Valider",submit,color,hover_color).pack(pady=(18,6))
    make_button(box,"Annuler",dashboard_page,GRAY,GRAY_DARK,
        text_color=TEXT_COLOR).pack()

# ========== 12. HISTORY ==========
def history_page():
    content_area,header=new_page("Historique")
    box=make_card(content_area)
    box.pack(fill="both",expand=True)
    rows=list(reversed(transactions[current_user]))
    make_table(box,rows,14).pack(fill="both",expand=True,padx=12,pady=12)
    make_label(content_area,"Revenus : "+format(total("income"),".3f")+" TND      Dépenses : "
        +format(total("expense"),".3f")+" TND",14,True).pack(pady=(10,0))

# ========== 13. CATEGORIES ==========
def categories_page(transaction_type="expense"):
    content_area,header=new_page("Catégories")
    tabs=ctk.CTkSegmentedButton(content_area,values=["Dépense","Revenu"],
        command=lambda label: categories_page(TYPE_FROM_LABEL[label]),
        selected_color=ORANGE,selected_hover_color=ORANGE_DARK,
        unselected_color=TEXT_COLOR,fg_color=TEXT_COLOR)
    tabs.set(TYPE_LABELS[transaction_type])
    tabs.pack(pady=(0,10))
    listbox=tk.Listbox(content_area,width=34,height=9,font=("Segoe UI",11),fg=TEXT_COLOR,
        relief="flat",highlightthickness=1,highlightbackground=GRAY_DARK,
        selectbackground=ORANGE,activestyle="none",exportselection=False)
    for name in my_categories(transaction_type):
        listbox.insert("end",name)
    listbox.pack()
    name_entry=make_entry(content_area,"Nom de la catégorie")
    name_entry.pack(pady=10)

    def edit_category(action):
        names=my_categories(transaction_type)
        name=name_entry.get().strip().capitalize()
        selected=listbox.curselection()
        if action!="add" and len(selected)==0:
            show_error("Sélectionnez une catégorie")
            return
        if action!="delete" and (name=="" or name in names):
            show_error("Écrivez un nom qui n'existe pas encore")
            return
        if action=="add":
            names.append(name)
        elif action=="rename":
            old_name=names[selected[0]]
            names[selected[0]]=name
            for transaction in transactions[current_user]:   # the history follows
                if transaction["type"]==transaction_type and transaction["category"]==old_name:
                    transaction["category"]=name
        else:
            del names[selected[0]]
        save_data()
        categories_page(transaction_type)
        show_success("Catégories mises à jour")

    make_button(content_area,"Ajouter",lambda: edit_category("add"),GREEN,GREEN_DARK).pack(pady=3)
    make_button(content_area,"Renommer la sélection",lambda: edit_category("rename")).pack(pady=3)
    make_button(content_area,"Supprimer la sélection",lambda: edit_category("delete"),
        RED,RED_DARK).pack(pady=3)
    make_button(content_area,"Retour à la saisie",lambda: transaction_page(transaction_type),
        GRAY,GRAY_DARK,text_color=TEXT_COLOR).pack(pady=3)

# ========== 14. STATISTICS ==========
def statistics_page():
    content_area,header=new_page("Statistiques")
    box=make_card(content_area)
    box.pack(fill="x")
    make_label(box,"Total par catégorie",15,True).pack(anchor="w",padx=18,pady=(12,6))
    draw_donut(box,260).pack(padx=18,pady=(0,18))
    expense_amounts=[transaction["amount"] for transaction in transactions[current_user] if transaction["type"]=="expense"]
    if len(expense_amounts)>0:
        row=ctk.CTkFrame(content_area,fg_color="transparent")
        row.pack(fill="x",pady=14)
        stat_card(row,"Plus grosse dépense",format(max(expense_amounts),".3f")+" TND",RED)
        stat_card(row,"Moyenne",format(sum(expense_amounts)/len(expense_amounts),".3f")+" TND",ORANGE)
        stat_card(row,"Nombre de dépenses",str(len(expense_amounts)),TEXT_COLOR)

# ========== 15. BUDGET ==========
def budget_page():
    content_area,header=new_page("Budget mensuel")
    box=make_card(content_area)
    box.pack(pady=20,ipadx=40,ipady=16)
    current_text="Aucun budget défini"
    if current_user in budgets:
        current_text="Budget actuel : "+format(budgets[current_user],".3f")+" TND"
    make_label(box,current_text,15,True).pack(pady=(20,12))
    amount_entry=make_entry(box,"Nouveau budget (TND)")
    amount_entry.pack()

    def submit():
        amount=read_amount(amount_entry.get())
        if amount is None:
            show_error("Écrivez un montant positif")
        else:
            budgets[current_user]=amount
            save_data()
            budget_page()
            show_success("Budget enregistré")

    make_button(box,"Valider",submit,GREEN,GREEN_DARK).pack(pady=12)

# ========== 16. CONVERTER ==========
def converter_page():
    content_area,header=new_page("Convertisseur")
    box=make_card(content_area)
    box.pack(pady=20,ipadx=40,ipady=16)
    make_label(box,"Montant à convertir",13,True).pack(pady=(18,4))
    amount_entry=make_entry(box,"ex : 100")
    amount_entry.pack()
    make_label(box,"Taux : 1 TND = ... FCFA",13,True).pack(pady=(12,4))
    rate_entry=make_entry(box,"")
    rate_entry.insert(0,str(FCFA_RATE))
    rate_entry.pack()
    result_label=make_label(box,"",20,True,ORANGE)

    def convert(direction):
        amount=read_amount(amount_entry.get())
        rate=read_amount(rate_entry.get())
        if amount is None or rate is None:
            show_error("Écrivez des nombres positifs")
            return
        message.configure(text="")
        if direction=="to_fcfa":
            result_label.configure(text=str(round(amount*rate))+" FCFA")
        else:
            result_label.configure(text=format(amount/rate,".3f")+" TND")

    make_button(box,"TND  →  FCFA",lambda: convert("to_fcfa"),
        GREEN,GREEN_DARK).pack(pady=(16,6))
    make_button(box,"FCFA  →  TND",lambda: convert("to_tnd")).pack()
    result_label.pack(pady=14)

# ========== 17. START ==========
load_data()
login_page()
window.mainloop()