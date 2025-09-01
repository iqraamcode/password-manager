import tkinter as tk
import sqlite3
from tkinter import messagebox
import smtplib
import random
from email.message import EmailMessage
import touchid

signed_in = "Not Signed In"

def update_usercredentials():
    updateusercredframe.tkraise()
    for widget in updateusercredframe.winfo_children():
        widget.destroy()

    updateusercredframe.grid_rowconfigure((0, 4), weight=1)  
    updateusercredframe.grid_columnconfigure((0, 3), weight=1)

    if signed_in == "Not Signed In":
        signed_in_error_label = tk.Label(updateusercredframe, bg="WHITE", fg="BLACK", text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        tk.Label(updateusercredframe, text=f"You are currently updating credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)

        conn = sqlite3.connect("password_manager.db")
        cursor = conn.cursor()
        cursor.execute("SELECT username, password_db, email FROM users WHERE username=?", (signed_in,))
        old_username, old_password, old_email = cursor.fetchone()
        conn.close()

        def updatecred():
            global signed_in

            newusername = newusername_e.get()
            newemail = newemail_e.get()
            newpassword = newpassword_e.get()

            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()

            cursor.execute("UPDATE users SET username=?, password_db=?, email=? WHERE username=?",(newusername, newpassword, newemail, signed_in))
            conn.commit()
            conn.close()

            signed_in = newusername
            userlabel.config(text=f"Signed in as: {signed_in}")
            messagebox.showinfo("Success", "Credentials updated!")
                
            
        tk.Label(updateusercredframe, text="Username:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
        tk.Label(updateusercredframe, text="Password:").grid(row=2, column=1, sticky="e", padx=10, pady=5)
        tk.Label(updateusercredframe, text="Email:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

        newusername_e = tk.Entry(updateusercredframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        newpassword_e = tk.Entry(updateusercredframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        newemail_e = tk.Entry(updateusercredframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        newusername_e.insert(0, old_username)
        newpassword_e.insert(0, old_password)
        newemail_e.insert(0, old_email)
        newusername_e.grid(row=1, column=2, padx=10, pady=5, sticky="w")
        newpassword_e.grid(row=2, column=2, padx=10, pady=5, sticky="w")
        newemail_e.grid(row=3, column=2, padx=10, pady=5, sticky="w")
            

        tk.Button(updateusercredframe, text="submit", command=updatecred).grid(row=4, column=2, padx=10, pady=5, sticky="w")
        
    

def update_passwords():
    updatepassframe.tkraise()
    for widget in updatepassframe.winfo_children():
        widget.destroy()

    updatepassframe.grid_rowconfigure((0, 4), weight=1)  
    updatepassframe.grid_columnconfigure((0, 3), weight=1)

    if signed_in == "Not Signed In":
        signed_in_error_label = tk.Label(updatepassframe, bg="WHITE", fg="BLACK", text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        tk.Label(updatepassframe, text=f"You are currently updating password credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)
def generate_password():
    genpassframe.tkraise()
    for widget in genpassframe.winfo_children():
        widget.destroy()

    genpassframe.grid_rowconfigure((0, 4), weight=1)  
    genpassframe.grid_columnconfigure((0, 3), weight=1)


    def genpass():
        password_chars = [
    'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z',
    'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
    '0','1','2','3','4','5','6','7','8','9',
    '!','"','#','$','%','&',"'",'(',')','*','+',
    ',','-','.','/',':',';','<','=','>','?','@',
    '[','\\',']','^','_','`','{','|','}','~'
]
        global password_generated

        password_generated = ""
        for x in range(8):
            password_generated += password_chars[random.randint(0,94)]

        print(password_generated)
        tk.Label(genpassframe, bg="WHITE", fg="BLACK", text=f"Your generated password is {password_generated}").grid(row=2, column=1, columnspan=2)
    def copy_to_clipboard():
        password = password_generated
        if password:
            addpassframe.clipboard_clear()     
            addpassframe.clipboard_append(password) 
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        else:
            messagebox.showwarning("Empty", "No password to copy!")

    copy_btn = tk.Button(genpassframe, text="Copy", command=copy_to_clipboard)
    copy_btn.grid(row=3, column=3, padx=5, pady=5)


    tk.Label(genpassframe, bg="WHITE", fg="BLACK", text="Click the button to make a password").grid(row=0, column=1, columnspan=2)
    tk.Button(genpassframe, text="Generate", command=genpass).grid(row=1, column=1, columnspan=2, pady=10)
    

    
def show_passwords():
    showpassframe.tkraise()
    for widget in showpassframe.winfo_children():
        widget.destroy()

    showpassframe.grid_rowconfigure((0, 4), weight=1)  
    showpassframe.grid_columnconfigure((0, 3), weight=1)




    if signed_in == "Not Signed In":
        signed_in_error_label = tk.Label(showpassframe, bg="WHITE", fg="BLACK", text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:


        text_area = tk.Text(showpassframe, wrap=tk.WORD, width=80, height=20)
        text_area.grid(row=0, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
        

        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()

        cursor.execute("SELECT website, website_username, website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))

        results = cursor.fetchall()

        conn.close()
        for website_db, username_db, pwd in results:
            print(website_db, username_db, pwd)
            text_area.insert(tk.END, f"Website: {website_db}\nUsername: {username_db}\nPassword: {pwd}\n\n")

    
def add_password():
    addpassframe.tkraise()
    for widget in addpassframe.winfo_children():
        widget.destroy()

    addpassframe.grid_rowconfigure((0, 4), weight=1)  
    addpassframe.grid_columnconfigure((0, 3), weight=1)


    def submit_add_pass():
        website = website_e.get()
        website_user = website_user_e.get()
        website_pass = website_pass_e.get()

        if not website or not website_user or not website_pass:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return

        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()

 
        cursor.execute("SELECT id FROM users WHERE username = ?", (signed_in,))
        result = cursor.fetchone()

        if result:
            user_id = result[0]
            cursor.execute(
                "INSERT INTO logins (user_id, website, website_username, website_password) VALUES (?, ?, ?, ?)",
                (user_id, website, website_user, website_pass)
            )
            conn.commit()
            messagebox.showinfo("Success", "Password saved successfully!")
        else:
            messagebox.showerror("Error", "No signed-in user found.")

        conn.close()

    if signed_in == "Not Signed In":
        signed_in_error_label = tk.Label(addpassframe, bg="WHITE", fg="BLACK", text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        tk.Label(addpassframe, text=f"You are currently adding password credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)
        tk.Label(addpassframe, text="Website:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
        tk.Label(addpassframe, text="Website Username:").grid(row=2, column=1, sticky="e", padx=10, pady=5)
        tk.Label(addpassframe, text="Website Password:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

        website_e = tk.Entry(addpassframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        website_user_e = tk.Entry(addpassframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        website_pass_e = tk.Entry(addpassframe, bg="#f0f0f0", fg="BLACK", relief="solid")
        website_e.grid(row=1, column=2, padx=10, pady=5, sticky="w")
        website_user_e.grid(row=2, column=2, padx=10, pady=5, sticky="w")
        website_pass_e.grid(row=3, column=2, padx=10, pady=5, sticky="w")

    tk.Button(addpassframe, text="Submit", command=submit_add_pass).grid(row=4, column=1, columnspan=2, pady=10)

        
def password_strength():
    strengthframe.tkraise()
    for widget in strengthframe.winfo_children():
        widget.destroy()

    strengthframe.grid_rowconfigure((0, 4), weight=1)  
    strengthframe.grid_columnconfigure((0, 3), weight=1)

    devop = tk.Label(strengthframe, bg="WHITE", fg="BLACK", text="still in development")
    devop.grid(row=0, column=1, columnspan=2)
    

def login_or_register():
    l_or_rframe.tkraise()
    for widget in l_or_rframe.winfo_children():
        widget.destroy()

    l_or_rframe.grid_rowconfigure((0, 3, 4), weight=1)  
    l_or_rframe.grid_columnconfigure((0, 3), weight=1) 

    tk.Button(l_or_rframe, text="Sign In", width=17, height=2, command=open_signin).grid(row=2, column=1, columnspan=2, padx=10, pady=10, sticky="ew")
    tk.Button(l_or_rframe, text="Sign Up", width=17, height=2, command=open_signup).grid(row=1, column=1, columnspan=2, padx=10, pady=10, sticky="ew")

def setup_database():
    conn = sqlite3.connect('password_manager.db')
    cursor = conn.cursor()

    # Users table for sign up
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_db TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            touchid_enabled INTEGER DEFAULT 0
        )
    ''')

    # Logins table 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            website TEXT NOT NULL,
            website_username TEXT NOT NULL,
            website_password TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()

def open_signup():
    signupframe.tkraise()
    for widget in signupframe.winfo_children():
        widget.destroy()

    signupframe.grid_rowconfigure((0, 4), weight=1)
    signupframe.grid_columnconfigure((0, 3), weight=1)

    tk.Label(signupframe, text="Username:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
    tk.Label(signupframe, text="Password:").grid(row=2, column=1, sticky="e", padx=10, pady=5)
    tk.Label(signupframe, text="Email:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

    e_user = tk.Entry(signupframe, bg="#f0f0f0", fg="BLACK", relief="solid")
    e_pass = tk.Entry(signupframe, bg="#f0f0f0", fg="BLACK", relief="solid")
    e_email = tk.Entry(signupframe, bg="#f0f0f0", fg="BLACK", relief="solid")
    e_user.grid(row=1, column=2, padx=10, pady=5, sticky="w")
    e_pass.grid(row=2, column=2, padx=10, pady=5, sticky="w")
    e_email.grid(row=3, column=2, padx=10, pady=5, sticky="w")
    
    def Submit_signup():
        username = e_user.get()
        email = e_email.get()
        password = e_pass.get()

        if not username or not email or not password:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return
        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()

        if result:
            messagebox.showerror("Error", "Username already exists.")
            conn.close()
            return
        cursor.execute("INSERT INTO users (username, password_db, email) VALUES (?, ?, ?)", (username, password, email))
        conn.commit()
        conn.close()
        s = smtplib.SMTP("smtp.gmail.com", 587)
        s.starttls()

        s.login("iqraamcode@gmail.com", "suvz aqze hlxj clwz")


        msg = EmailMessage()
        msg["Subject"] = "User Credentials"
        msg["From"] = "iqraamcode@gmail.com"
        msg["To"] = email

        msg.set_content(f"Welcome {username}, here are your account details,\n\nUsername = {username}\nPassword = {password}\nRegistered email = {email}\n\nPlease take note of this for future use")


        s.send_message(msg)

        messagebox.showinfo("sign up successful, please log in")
        signupframe.destroy()
    tk.Button(signupframe, text="Submit", command=Submit_signup).grid(row=4, column=1, columnspan=2, pady=10)

def open_signin():
    signinframe.tkraise()
    for widget in signinframe.winfo_children():
        widget.destroy()

    signinframe.grid_rowconfigure((0, 4), weight=1)
    signinframe.grid_columnconfigure((0, 3), weight=1)
    
    tk.Label(signinframe, text="Username: ").grid(row=0, column=1, sticky="e", padx=10, pady=5)
    e_user = tk.Entry(signinframe, bg="#f0f0f0", fg="BLACK", relief="solid")
    e_user.grid(row=0, column=2, padx=10, pady=5)

    tk.Label(signinframe, text="Password: ").grid(row=1, column=1, sticky="e", padx=10, pady=5)
    e_pass = tk.Entry(signinframe, bg="#f0f0f0", fg="BLACK", relief="solid")
    e_pass.grid(row=1, column=2, padx=10, pady=5)
    def Submit_signin():
        global username
        username = e_user.get()
        password = e_pass.get()

        def Submit_otp():
            global signed_in

            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT touchid_enabled FROM users WHERE username=?", (username,))
            result = cursor.fetchone()

            if result and result[0] == 1:  
                try:
                    if not touchid.authenticate("Confirm with Touch ID to finish login"):
                        messagebox.showerror("Error", "Touch ID failed or cancelled.")
                        conn.close()
                        return
                except Exception as e:
                    messagebox.showerror("Touch ID Error", str(e))
                    conn.close()
                    return
                    
            signed_in = username
            userlabel.config(text=f"Signed in as: {signed_in}")

            def toggle_touchid():
                new_value = 1 if touchid_var.get() else 0
                conn = sqlite3.connect('password_manager.db')
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET touchid_enabled=? WHERE username=?", (new_value, username))
                conn.commit()
                if new_value == 1:
                    messagebox.showinfo("Touch ID", "Touch ID enabled for your account.")
                else:
                    messagebox.showinfo("Touch ID", "Touch ID disabled for your account.")

            touchid_var = tk.IntVar(value=0)
            
            if result: 
                touchid_var.set(result[0])    

            tk.Checkbutton(signinframe, text="Enable Touch ID for this account", variable=touchid_var, command=toggle_touchid).grid(row=6, column=1, columnspan=2, pady=10)

            conn.close()
                
        if not username or not password:
            messagebox.showwarning("Missing", "Fill in all fields.")
        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()

        cursor.execute("SELECT password_db FROM users WHERE username = ?", (username,))
        
        result = cursor.fetchone()
        if not result or result[0] != password:
            messagebox.showwarning("Error", "Wrong password entered")
            conn.close()
            return
        
        cursor.execute("SELECT id, email FROM users WHERE username = ?", (username,))
        result_2 = cursor.fetchone()
        conn.close()

        if result_2:
            messagebox.showinfo("Welcome", f"Signed in as {username}")
            userid, user_email = result_2
            otp = ""

            for x in range(6):
                otp += str(random.randint(0,9))

            print(otp)


            s = smtplib.SMTP("smtp.gmail.com", 587)
            s.starttls()

            s.login("iqraamcode@gmail.com", "suvz aqze hlxj clwz")


            msg = EmailMessage()
            msg["Subject"] = "OTP Verification"
            msg["From"] = "iqraamcode@gmail.com"
            msg["To"] = user_email

            msg.set_content("Your otp is " + otp)


            s.send_message(msg)

            e_otp = tk.Entry(signinframe, bg="#f0f0f0", fg="BLACK", relief="solid")
            e_otp.grid(row=4, column=1, columnspan=2, pady=5)

            tk.Label(signinframe, text=f"Enter your OTP code sent to {user_email}").grid(row=3,column=1, columnspan=2)
            tk.Button(signinframe, text="Submit OTP", command=Submit_otp).grid(row=5, column=1, columnspan=2, pady=10)
        else:
            messagebox.showerror("Error", "Username not found")

        

    tk.Button(signinframe, text="Submit", command=Submit_signin).grid(row=2, column=1, columnspan=2, pady=10)
def run():
    global mainframe, l_or_rframe, sideframe, signupframe, signinframe, userlabel, strengthframe, addpassframe, showpassframe, genpassframe, updatepassframe, updateusercredframe

    root = tk.Tk()
    root.geometry("900x600")
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(1, weight=1)
    root.title("Iqraam's password manager")
    
    
    mainframe = tk.Frame(root, bg="white")
    mainframe.grid(row=0, column=1, sticky="nsew")
    mainframe.grid_rowconfigure(0, weight=1)
    mainframe.grid_columnconfigure(0, weight=1)

                             
    sideframe = tk.Frame(root, width=200, bg="#ececec")
    sideframe.grid(row=0, column=0, sticky="ns")
    sideframe.grid_propagate(False)
        
    l_or_rframe = tk.Frame(mainframe, bg="white")
    l_or_rframe.grid(row=0, column=0, sticky="nsew")
    
    signupframe = tk.Frame(mainframe, bg="white")
    signupframe.grid(row=0, column=0, sticky="nsew")
    
    signinframe = tk.Frame(mainframe, bg="white")
    signinframe.grid(row=0, column=0, sticky="nsew")

    strengthframe = tk.Frame(mainframe, bg="white")
    strengthframe.grid(row=0, column=0, sticky="nsew")

    addpassframe = tk.Frame(mainframe, bg="white")
    addpassframe.grid(row=0, column=0, sticky="nsew")

    showpassframe = tk.Frame(mainframe, bg="white")
    showpassframe.grid(row=0, column=0, sticky="nsew")
    
    genpassframe = tk.Frame(mainframe, bg="white")
    genpassframe.grid(row=0, column=0, sticky="nsew")

    updatepassframe = tk.Frame(mainframe, bg="white")
    updatepassframe.grid(row=0, column=0, sticky="nsew")

    updateusercredframe = tk.Frame(mainframe, bg="white")
    updateusercredframe.grid(row=0, column=0, sticky="nsew")

    
    userlabel = tk.Label(sideframe, text=signed_in)
    userlabel.grid(row=0, column=0, sticky="we", padx=5, pady=5)


    lr_btn = tk.Button(sideframe, text="login/register", width=17, height=2, command=login_or_register, anchor="center").grid(row=1, column=0, sticky="we", padx=5, pady=5)

    strength_btn = tk.Button(sideframe, text="Password Strength", width=17, height=2, command=password_strength, anchor="center").grid(row=3, column=0, sticky="we", padx=5, pady=5)

    addpass_btn = tk.Button(sideframe, text="Add password", width=17, height=2, command=add_password, anchor="center").grid(row=4, column=0, sticky="we", padx=5, pady=5)

    showpass_btn = tk.Button(sideframe, text="show passwords", width=17, height=2, command=show_passwords, anchor="center").grid(row=5, column=0, sticky="we", padx=5, pady=5)

    genpass_btn = tk.Button(sideframe, text="Generate password", width=17, height=2, command=generate_password, anchor="center").grid(row=7, column=0, sticky="we", padx=5, pady=5)

    updatepass_btn = tk.Button(sideframe, text="update passwords", width=17, height=2, command=update_passwords, anchor="center").grid(row=6, column=0, sticky="we", padx=5, pady=5)

    updateusercred_btn = tk.Button(sideframe, text="update user credentials", width=17, height=2, command=update_usercredentials, anchor="center").grid(row=2, column=0, sticky="we", padx=5, pady=5)

    root.mainloop()

if __name__ == "__main__":
    setup_database()
    run()




