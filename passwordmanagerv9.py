#Libraries used
import customtkinter as ctk
from customtkinter import CTkImage
import tkinter as tk
from tkinter import ttk
from ttkbootstrap.widgets import Meter
from tkinter import colorchooser
import sqlite3
from tkinter import messagebox
import smtplib
import random
import string
from email.message import EmailMessage
import touchid
from PIL import Image, ImageTk
import bcrypt
import time
from reportlab.pdfgen import canvas
from reportlab.lib import pdfencrypt
from reportlab.lib.pagesizes import A4
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
from base64 import urlsafe_b64encode



buttons = []
signed_in = "Not Signed In"
user_colour="blue"
text_colour = "white"
c_a = "<"
attempts = 5
seconds = 180
key = ""
m_password = ""
m_user = ""

TIME_LEFT = 120
last_activity = time.time()
warning_shown = False

def reset_timer(event=None):
    global last_activity, warning_shown
    # Resets timer and removes warning shown to the user
    last_activity = time.time()
    if warning_shown:
        toplevel.destroy()
        warning_shown = False

def check_inactivity():
    global warning_shown, toplevel, timer_label

    remaining = TIME_LEFT - int(time.time() - last_activity)    #(120s of allowed inactivity - elapsed time user was inactive)

    if remaining <= 0:
        logout()    # Logs user out if they have been inactive for more than 2 minutes, calls function
        return

    # Show warning popup when 10 seconds left
    if remaining <= 30 and not warning_shown:
        warning_shown = True
        toplevel = ctk.CTkToplevel(root)
        toplevel.title("Session Timeout")
        toplevel.geometry("300x120")
        toplevel.grab_set()

        # Text to display time left (initialised)
        timer_label = ctk.CTkLabel(toplevel, text="", font=ctk.CTkFont(size=16, weight="bold"))
        timer_label.pack(expand=True, pady=30)
        # Button to click if user wants to stay logged in 
        ctk.CTkButton(toplevel, text="Stay Logged In", command=reset_timer).pack(pady=10)


    if warning_shown:
        # Text to display time left 
        timer_label.configure(text=f"Logging out in {remaining} seconds")

    root.after(1000, check_inactivity)

def logout():
    global signed_in
    print("User logged out due to inactivity")
    # Logs user out if they have been inactive for more than 2 minutes
    if signed_in != "Not Signed In":
        signed_in = "Not Signed In"
    root.destroy()
    # Error message
    messagebox.showinfo("Logged out", "You have been logged out due to inactivity")

def framechange():
    global c_a
    if c_a == "<":
        # Collapse side menu to display only icons and make right side screen bigger
        c_a = ">"
        arrowbtn.configure(text=c_a)
        sideframe.configure(width=50)
        for b in buttons:
            b.configure(anchor="we")
            b.grid_configure(padx=0)
    else:
        c_a = "<"
        # Expand side menu to display only icons and make right side screen smaller
        arrowbtn.configure(text=c_a)
        sideframe.configure(width=275)
        for b in buttons:
            b.configure(anchor="")
            b.grid_configure(padx=5)





    
    
def user_settings():
    # Show the frame        
    usersettingframe.tkraise()
    
    # Clear existing widgets
    for widget in usersettingframe.winfo_children():
        widget.destroy()
        
    # Configure rows and columns for layout
    usersettingframe.grid_rowconfigure((0, 4), weight=1)  
    usersettingframe.grid_columnconfigure((0, 3), weight=1)

    # Checks if user is logged in or not   
    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(usersettingframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        def logout():
            global signed_in
            # Logs user out, setting global variable of current logged in person to not signed in
            signed_in = "Not Signed In"
            userlabel.configure(text=signed_in)
            return messagebox.showinfo("Success", "Successfully logged out.")
        def offline_export():
            # Offline mode

            
            # Sets password to open PDF file and blocks permissions to edit, print, copy and annotate the pdf file
            pw = pdfencrypt.StandardEncryption(
                userPassword=str(m_password),
                ownerPassword=str(m_password),
                canPrint=0,
                canModify=0,
                canCopy=0,
                canAnnotate=0

            )
            # Creates canvas for objects to be displayed on the pdf file
            c = canvas.Canvas(
                f"Lockly_{m_user}.pdf",
                pagesize=A4,
                encrypt=pw
            )

            width, height = A4  # initialise width and height of pdf page

            # Puts logo on pdf file
            c.drawImage(
                "assets/light_mode_logo.png",
                250,
                height - 120,      
                width=120,
                height=100,
                mask='auto'
            )


            # Title below logo
            c.setFont("Helvetica-Bold", 22)
            c.drawCentredString(width / 2, height - 100, f"{m_user} password credentials")

            # Subtitle
            c.setFont("Helvetica", 10)
            c.drawCentredString(width / 2, height - 120, "Offline access only — delete after use")


            y = height - 150  # start near top

            # Gathers all password credentials stored on users account
            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT website, website_username, website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
            results = cursor.fetchall()
            conn.close()
            # Selects password credentials stored on users account



            for website_db, username_db, pwd in results:
                f = Fernet(key)
                # Decrypts password credentials and adds them to pdf file

                decrypted_website_db = f.decrypt(website_db)
                decrypted_website_db = (decrypted_website_db).decode('utf-8')

                decrypted_pwd = f.decrypt(pwd)
                decrypted_pwd = (decrypted_pwd).decode('utf-8')

                decrypted_username_db = f.decrypt(username_db)
                decrypted_username_db = (decrypted_username_db).decode('utf-8')

                if y < 80:  # near bottom of page
                    c.showPage()
                    y = height - 150

                    # redraw header on new page
                    c.setFont("Helvetica-Bold", 22)
                    c.drawCentredString(width / 2, height - 60, f"{m_user} password credentials")
                    c.setFont("Helvetica", 10)
                    c.drawCentredString(width / 2, height - 80, "Offline access only — delete after use")

                c.setFont("Helvetica-Bold", 10)
                c.drawString(40, y, f"Website: {decrypted_website_db}")
                y -= 16

                c.setFont("Helvetica", 10)
                c.drawString(40, y, f"Username: {decrypted_username_db}")
                y -= 16

                c.drawString(40, y, f"Password: {decrypted_pwd}")
                y -= 30

            c.save()    # Saves PDF file
            
        # Buttons for settings features            
        modebtn = ctk.CTkButton(usersettingframe, text="System appearence", command=systemsettings, font=("Arial", 15, "bold"), border_width=0, width=170, height=40)
        modebtn.grid(row=0, column=0, sticky="e", padx=5, pady=5)

        
        updateusercred_btn = ctk.CTkButton(usersettingframe, text="update user credentials", image=gear_icon, command=update_usercredentials, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
        updateusercred_btn.grid(row=3, column=0, sticky="e", padx=5, pady=5)

        offline_btn = ctk.CTkButton(usersettingframe, text="Offline mode", image=gear_icon, command=offline_export, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
        offline_btn.grid(row=4, column=0, sticky="e", padx=5, pady=5)

        logoutbtn = ctk.CTkButton(usersettingframe, text="logout", command=logout, font=("Arial", 15, "bold"), border_width=0, width=170, height=40)
        logoutbtn.grid(row=5, column=0, sticky="e", padx=5, pady=5)
        
def systemsettings():
    # Show the frame    
    modeframe.tkraise()
    # Clear existing widgets
    for widget in deletepassframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    modeframe.grid_rowconfigure((0, 4), weight=1)  
    modeframe.grid_columnconfigure((0, 3), weight=1)
    
    def choose_colour():
        global user_colour
        global text_colour
        
        def text_colour_decider(hex_colour):
            hex_colour = hex_colour.lstrip("#") # Removes # from hex value

            # Splits Hex value into its specific hexadicimal RGB value
            r = int(hex_colour[0:2], 16)   
            g = int(hex_colour[2:4], 16)
            b = int(hex_colour[4:6], 16)

            # Calculate brightness of colour
            brightness = (0.299 * r + 0.587 * g + 0.114 * b)

            if brightness > 186:
                return "black"  # Sets text colour to black or white depending on brightness of colour
            else:
                return "white"

        # Allows user to pick colour and makes changes
        colour = colorchooser.askcolor(title="Pick a Colour")
        if colour[1] is not None:
            # Saves user choice of colour
            user_colour = colour[1]
            text_colour = text_colour_decider(user_colour)
            for b in buttons:
                # Changes colour of buttons and text on side menu
                b.configure(fg_color = user_colour, text_color=text_colour)
    def toggle_system_mode():
        # Toggle dark mode and light mode
        if switch.get() == 1:
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")

    def savechoice():
        global text_colour
        global user_colour
        # Saves users changes in database
        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET text_choice = ?, colour_choice = ? WHERE username = ?", (text_colour, user_colour, signed_in))
        conn.commit()
        conn.close()
        messagebox.showinfo("success", "Colour option saved!")

    # Switch to toggle dark mode and light mode
    ctk.CTkLabel(modeframe, text="Light Mode").grid(row=0, column=0, columnspan=2)
    switch = ctk.CTkSwitch(modeframe, text="", command=toggle_system_mode)
    switch.grid(row=0, column=1, columnspan=2)
    ctk.CTkLabel(modeframe, text="Dark Mode").grid(row=0, column=2, columnspan=2)

    # Button to change colour of buttons in GUI
    c_btn = ctk.CTkButton(modeframe, text="Pick a Color", command=choose_colour)
    c_btn.grid(row=1, column=1, columnspan=2)

    # Save user colour choice
    ctk.CTkButton(modeframe, text="Save", command=savechoice).grid(row=2, column=1, columnspan=2)


def delete_pass():
    # Show the frame    
    deletepassframe.tkraise()
    
    # Clear existing widgets
    for widget in deletepassframe.winfo_children():
        widget.destroy()
        
    # Configure rows and columns for layout

    deletepassframe.grid_rowconfigure((0, 4), weight=1)  
    deletepassframe.grid_columnconfigure((0, 3), weight=1)
    
    # Checks if user is logged in

    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(deletepassframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        ctk.CTkLabel(deletepassframe, text=f"You are currently deleting password credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)
        s_websites = []
        selected_user = None
        selected_pass = None
        selected_web = None
        selected_id = None

        def delete_cred():
            
            # Deletes selected password credentials from database
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM logins WHERE id = (SELECT id FROM logins WHERE user_id = (SELECT id FROM users WHERE username = ?) AND website = ? AND website_username = ? AND website_password = ? LIMIT 1)",(signed_in, selected_web, selected_user, selected_pass))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Credential deleted!")
        
        def on_select(value):
            nonlocal selected_user, selected_pass, selected_web, selected_id
            
            # Saves encrypted selected website in identifier
            selected_web = website_map[value]

            print("You selected:", selected_web)
            
            # Selects password credentials from users account
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("SELECT logins.id, website, website_password, website_username from logins JOIN users ON logins.user_id = users.id WHERE users.username = ? AND website = ?", (signed_in, selected_web))
            selected_id, selected_web, selected_pass, selected_user = cursor.fetchone()
            conn.close()

            print(selected_id)
            f = Fernet(key)
            username_map = {}  # Map the decrypted values
            password_map = {}
            web_map = {}
            
            # Decrypt selected credentials
            for x in selected_web:
                y = f.decrypt(selected_web).decode("utf-8")
                web_map[y] = x
                
            for x in selected_user:
                y = f.decrypt(selected_user).decode("utf-8")
                username_map[y] = x
                
            for x in selected_pass:
                y = f.decrypt(selected_pass).decode("utf-8")
                password_map[y] = x

            ctk.CTkLabel(deletepassframe, text=f"You are currently deleting password credentials from {signed_in}: \nwebsite: {list(web_map.keys())} \nusername: {list(username_map.keys())} \npassword: {list(password_map.keys())}").grid(row=2, column=1, columnspan=2, padx=10, pady=5)
            # Submit button

            ctk.CTkButton(deletepassframe, text="submit", fg_color = user_colour, text_color=text_colour, command=delete_cred).grid(row=3, column=1, sticky="e", padx=10, pady=5)


        # Selects all websites stored on database for user and stores in dictionary
        conn = sqlite3.connect("password_manager.db")
        cursor = conn.cursor()
        cursor.execute("SELECT website from logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
        s_websites = [row[0] for row in cursor.fetchall()]
        conn.close()

        
        f = Fernet(key)
        website_map = {}  # Map the decrypted values

        for encrypted_web in s_websites:
            # Maps decrypted values into 
            decrypted = f.decrypt(encrypted_web).decode("utf-8")
            website_map[decrypted] = encrypted_web

        ctk.CTkLabel(deletepassframe, text="please select the website of the credentials you want to update").grid(row=1, column=1, columnspan=2, padx=10, pady=5)
        # Combo box to allow user to select website
        combo = ctk.CTkComboBox(deletepassframe, values=list(website_map.keys()), command=on_select)
       
        combo.grid(row=2, column=1, sticky="e", padx=10, pady=5)

def update_usercredentials():
    # Show the frame
    updateusercredframe.tkraise()

    # Clear existing widgets    
    for widget in updateusercredframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    updateusercredframe.grid_rowconfigure((0, 4), weight=1)  
    updateusercredframe.grid_columnconfigure((0, 3), weight=1)

    # Checks if user is logged in
    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(updateusercredframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        ctk.CTkLabel(updateusercredframe, text=f"You are currently updating credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)

        # Selects old user credentials from database
        conn = sqlite3.connect("password_manager.db")
        cursor = conn.cursor()
        cursor.execute("SELECT username, password_db, email FROM users WHERE username=?", (signed_in,))
        old_username, old_password, old_email = cursor.fetchone()
        conn.close()

        def updatecred():
            global signed_in

            upper_char = False
            lower_char = False
            digit_char = False
            special_char = False

            # Stores user input from entry box into identifier
            newusername = newusername_e.get()
            newemail = newemail_e.get()
            newpassword = newpassword_e.get()
            oldpassword_e_var = oldpassword_e.get()

            # Selects old hashed password from databse
            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT password_db FROM users WHERE username=?", (signed_in,))
            result=cursor.fetchone()

            storedhashedpass = result[0]

            if isinstance(storedhashedpass, str):
                storedhashedpass = storedhashedpass.encode()    # Encodes hashed password if it is a string

            # Checks if old hashed password matches user input
            if not bcrypt.checkpw(oldpassword_e_var.encode(), storedhashedpass):
                conn.close()
                messagebox.showerror("Error", "Wrong old password")
                return

            # Presence check
            if not newusername or not newemail or not newpassword or not oldpassword_e_var:
                messagebox.showwarning("Missing", "Fill in all fields.")
                return

            #Checks length of username and password
            if (len(newusername) < 5 or len(newusername) >12):
                messagebox.showwarning("Error", "Invalid intput, Username too short or too long")
                return
            if (len(newpassword) < 6 or len(newpassword) >20):
                messagebox.showwarning("Error", "Invalid intput, Password too short or too long")
                return

            # Checks for @ and . in email
            if "." not in newemail and "@" not in newemail:
                messagebox.showwarning("Error", "Email must be valid")
                return
            
            tld = newemail.split(".")[-1] # Seperates tld from email input to check length is valid
            if len(tld) < 2:
                messagebox.showwarning("Error", "Email TLD is too short.")
                return
         
            # Checks for lower case, upper case, digits and special characters
            for x in newpassword:
                if x.islower():
                    lower_char = True
                if x.isdigit():
                    digit_char = True
                if x.isupper():
                    upper_char = True
                if not(x.isalnum()):
                    special_char = True
            # Displays errors       
            if upper_char != True:
                messagebox.showwarning("Error", "Invalid intput, Password needs at least one upper case letter")
                return
                
            if lower_char != True:
                messagebox.showwarning("Error", "Invalid intput, Password needs at least one lower case letter")    
                return     
                
            if digit_char != True:
                messagebox.showwarning("Error", "Invalid intput, Password needs at least one digit")
                return
                
            if special_char != True:
                messagebox.showwarning("Error", "Invalid intput, Password needs at least one  special character")
                return
                        

            if (upper_char == True) and (lower_char == True) and (digit_char == True) and (special_char == True):
                # Opens database and selects username if it exists
                conn = sqlite3.connect('password_manager.db')
                cursor = conn.cursor()
            # Only check username uniqueness IF it was changed
            if newusername != old_username:
                cursor.execute("SELECT 1 FROM users WHERE username = ?", (newusername,))
                if cursor.fetchone():
                    conn.close()
                    messagebox.showerror("Error", "Username already exists.")
                    return

            # Hash new password
            newhashedpass = bcrypt.hashpw(newpassword.encode(), bcrypt.gensalt())

            print(key)


            # Selects all password credentials and decrypts them
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("SELECT logins.id, website, website_username, website_password from logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
            rows = cursor.fetchall()
            conn.close()
            f_old = Fernet(key)
            decrypted_logins = []
            for login_id, website_enc, website_user_enc, website_pass_enc in rows:
                # stores them in an array
                decrypted_logins.append((
                    login_id,
                    f_old.decrypt(website_enc),
                    f_old.decrypt(website_user_enc),
                    f_old.decrypt(website_pass_enc),
                ))


            # New key
            password_key = bytes(newpassword, "utf-8")
            salt = b"m1oPwOfs9rwh430wLlRmjg=="  # Fixed salt
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100_000,
            )
            
            new_key = urlsafe_b64encode(kdf.derive(password_key))

            f_new = Fernet(new_key)

            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()

            # Updates database with new encrypted credentials
            for login_id, website, username, pwd in decrypted_logins:
                cursor.execute("UPDATE logins SET website = ?, website_username = ?, website_password = ? WHERE id = ?", (f_new.encrypt(website), f_new.encrypt(username), f_new.encrypt(pwd), login_id))

            conn.commit()
            conn.close()


            # Updates saved user credential in database with new credentials
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET username=?, password_db=?, email=? WHERE username=?",(newusername, newhashedpass, newemail, signed_in))
            conn.commit()
            conn.close()

            signed_in = newusername
            userlabel.configure(text=f"Signed in as: {signed_in}")
            messagebox.showinfo("Success", "Credentials updated!")


            # Sends confirmation email to user
            s = smtplib.SMTP("smtp.gmail.com", 587)
            s.starttls()
            s.login("iqraamcode@gmail.com", "suvz aqze hlxj clwz")

            msg = EmailMessage()
            msg["Subject"] = "User Credentials"
            msg["From"] = "iqraamcode@gmail.com"
            msg["To"] = newemail

            msg.set_content(f"Welcome {newusername}, here are your new account details,\n\nUsername = {newusername}\nPassword = {newpassword}\nRegistered email = {newemail}\n\nPlease take note of this for future use")

            s.send_message(msg)

        # Text for instructions    
        ctk.CTkLabel(updateusercredframe, text="Old Password:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
        
        ctk.CTkLabel(updateusercredframe, text="Username:").grid(row=2, column=1, sticky="e", padx=10, pady=5)

        ctk.CTkLabel(updateusercredframe, text="New Password:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

        ctk.CTkLabel(updateusercredframe, text="Email:").grid(row=4, column=1, sticky="e", padx=10, pady=5)


        # Entry boxes for old password and new user credentials
        oldpassword_e = ctk.CTkEntry(updateusercredframe, placeholder_text="Enter your old password", width=200)

        newusername_e = ctk.CTkEntry(updateusercredframe, placeholder_text=" Enter your new username", width=200)

        newpassword_e = ctk.CTkEntry(updateusercredframe, placeholder_text="Enter your new password", width=200)

        newemail_e = ctk.CTkEntry(updateusercredframe, placeholder_text="Enter your new email", width=200)


        # Already writes old username and old email in username and email entry boxes
        newusername_e.insert(0, old_username)

        newemail_e.insert(0, old_email)

        
        oldpassword_e.grid(row=1, column=2, padx=10, pady=5, sticky="w")

        newusername_e.grid(row=2, column=2, padx=10, pady=5, sticky="w")

        newpassword_e.grid(row=3, column=2, padx=10, pady=5, sticky="w")

        newemail_e.grid(row=4, column=2, padx=10, pady=5, sticky="w")


        # Submit button
        ctk.CTkButton(updateusercredframe, text="submit", fg_color = user_colour, text_color=text_colour, command=updatecred).grid(row=5, column=2, padx=10, pady=5, sticky="w")
        
def update_passwords():
    # Show the frame    
    updatepassframe.tkraise()
    # Clear existing widgets
    for widget in updatepassframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    updatepassframe.grid_rowconfigure((0, 4), weight=1)  
    updatepassframe.grid_columnconfigure((0, 3), weight=1)

    # Checks if user is logged in
    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(updatepassframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        s_websites = [] # Array for storing all credentials stored on a users account

        ctk.CTkLabel(updatepassframe, text=f"You are currently updating password credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)

        # Selects all credentials stored on a users account
        conn = sqlite3.connect("password_manager.db")
        cursor = conn.cursor()
        cursor.execute("SELECT website from logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))

        # Puts all credentials in a list
        s_websites = [row[0] for row in cursor.fetchall()]
        conn.close()
        f = Fernet(key)
        website_map = {}  # Map the decrypted values

        for encrypted_web in s_websites:
            # Decrypt all values and puts it in dictionary/map
            decrypted = f.decrypt(encrypted_web).decode("utf-8")
            website_map[decrypted] = encrypted_web
        
        newusername_e = None
        newpassword_e = None
        selected_web = None
        
        def updatewebsitecred():
            # Gets user input for new username and password and stores into identifier
            newusername = newusername_e.get()
            newpassword = newpassword_e.get()
            
            # Checks for spaces
            if " " in newusername:
                messagebox.showwarning("Error", "Username must not contain spaces")
                return
            
            if " " in newpassword:
                messagebox.showwarning("Error", "Password must not contain spaces")
                return
            
            # Encrypts new credentials
            newusername = bytes(newusername, 'utf-8')
            encrypted_website_user = f.encrypt(newusername)
            newpassword = bytes(newpassword, 'utf-8')
            encrypted_website_pass = f.encrypt(newpassword)

            # Updates database with new credentials 

            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("UPDATE logins SET website_username = ?, website_password = ? WHERE user_id = (SELECT id FROM users WHERE username = ?) AND website = ?", (encrypted_website_user, encrypted_website_pass, signed_in, selected_web))
            conn.commit()
            conn.close()
            # Display success message 
            messagebox.showinfo("Success", "Credentials updated!")
            
        def on_select(value):
            nonlocal newusername_e, newpassword_e, selected_web
            selected_web = website_map[value]
            print("You selected:", selected_web)

            # Selects credentials user selected from combo box
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("SELECT website_username, website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ? AND logins.website = ?", (signed_in, selected_web))
            row = cursor.fetchone()
            conn.close()

            old_username, old_password = row

            # Decrypts values and maps them onto dictionary
            f = Fernet(key)
            old_username_map = {}  # Map the decrypted values
            old_password_map = {}
            for x in old_username:
                y = f.decrypt(old_username).decode("utf-8")
                old_username_map[y] = x

            for x in old_password:
                y = f.decrypt(old_password).decode("utf-8")
                old_password_map[y] = x


            # Entry boxes for new credentials

            ctk.CTkLabel(updatepassframe, text="New Username:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

            ctk.CTkLabel(updatepassframe, text="New Password:").grid(row=4, column=1, sticky="e", padx=10, pady=5)


            newusername_e = ctk.CTkEntry(updatepassframe, placeholder_text="Enter your new username", width=200)

            newpassword_e = ctk.CTkEntry(updatepassframe, placeholder_text="Enter your new password", width=200)


            # Insert old credentials into entry box so user can edit it
            newusername_e.insert(0, list(old_username_map.keys()))

            newpassword_e.insert(0, list(old_password_map.keys()))


            newusername_e.grid(row=3, column=2, padx=10, pady=5, sticky="w")

            newpassword_e.grid(row=4, column=2, padx=10, pady=5, sticky="w")


            # Submit button
            ctk.CTkButton(updatepassframe, text="submit", fg_color = user_colour, text_color=text_colour, command=updatewebsitecred).grid(row=5, column=2, padx=10, pady=5, sticky="w")



        # Combo box for user to select website to update
        ctk.CTkLabel(updatepassframe, text="please select the website of the credentials you want to update").grid(row=1, column=1, columnspan=2, padx=10, pady=5)
        combo = ctk.CTkComboBox(updatepassframe, values=list(website_map.keys()), command=on_select)
        combo.grid(row=2, column=1, sticky="e", padx=10, pady=5)

        
def generate_password():
    length = 6  # Minimum length of password user can select
    slider_var = ctk.IntVar(value=6)    # Variable for slider for length of password user can select

    # Boolean variables 
    digit_selected_var = ctk.BooleanVar(value=True) 
    upper_selected_var = ctk.BooleanVar(value=True)
    lower_selected_var = ctk.BooleanVar(value=True)
    special_selected_var = ctk.BooleanVar(value=True)

    # Show the frame
    genpassframe.tkraise()
    # Clear existing widgets    
    for widget in genpassframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    genpassframe.grid_rowconfigure((0, 4), weight=1)  
    genpassframe.grid_columnconfigure((0, 3), weight=1)

    def genpass():
        global password_generated
        password_chars = []
        all_chars = []
        length = slider_var.get()

        # Range check
        if length < 6 or length > 20:
            messagebox.showerror("Range error", "selected range is too long or short")
            return
        
        
        # Checks if user selects lower case characters, will add random lowercase letter to generated password if true
        if lower_selected_var.get():
            password_chars.append(random.choice(string.ascii_lowercase))
            all_chars += string.ascii_lowercase

        # Checks if user selects upper case characters, will add random uppercase letter to generated password if true
        if upper_selected_var.get():
            password_chars.append(random.choice(string.ascii_uppercase))
            all_chars += string.ascii_uppercase

        # Checks if user selects number characters, will add random number to generated password if true
        if digit_selected_var.get():
            password_chars.append(random.choice(string.digits))
            all_chars += string.digits

        # Checks if user selects special characters, will add random special character to generated password if true
        if special_selected_var.get():
            password_chars.append(random.choice(string.punctuation))
            all_chars += string.punctuation

        # If nothing selected, use everything
        if not all_chars:
            all_chars = (
                string.ascii_lowercase +
                string.ascii_uppercase +
                string.digits +
                string.punctuation
            )

        # Fill remaining length
        while len(password_chars) < length:
            password_chars.append(random.choice(all_chars))

        # Randomise order
        random.shuffle(password_chars)

        password_generated = "".join(password_chars)
        print(password_generated)
        # Displays generated password on the screen
        password_label.configure(text=f"Your generated password is {password_generated}")
    
    def copy_to_clipboard():
        password = password_generated
        if password:
            # Copies generated password onto clipboard
            genpassframe.clipboard_clear()     
            genpassframe.clipboard_append(password) 
            # Success message
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        else:
            # Error message
            messagebox.showwarning("Empty", "No password to copy!")

    def update_length(value):
        # Text on screen to display what length user selected
        slider_label.configure(text=f"Length: {int(float(value))}")

    # Button to copy generated password
    copy_btn = ctk.CTkButton(genpassframe, fg_color = user_colour, text_color=text_colour, text="Copy", command=copy_to_clipboard)
    copy_btn.grid(row=6, column=3, padx=5, pady=5)

    ctk.CTkLabel(genpassframe, text="Click the button to make a password").grid(row=0, column=1, columnspan=2)   # Text to display instruction to generate password

    # Scale/slider for user to select length of password they want
    scale = ctk.CTkSlider(genpassframe, from_=6, to=15, number_of_steps=9, variable=slider_var, command=update_length, width=300, height=30)
    scale.grid(row=4, column=1, columnspan=2, padx=10, pady=5)  
    slider_label = ctk.CTkLabel(genpassframe, text="Length: 6") # Display text of slider
    slider_label.grid(row=3, column=1, columnspan=2, padx=10, pady=5)

    # Checkboxes for user to select digit, special character, upper case and lower case characters
    ctk.CTkCheckBox(genpassframe, text="Digit", variable=digit_selected_var).grid(row=1, column=1, columnspan=2, pady=10)
    ctk.CTkCheckBox(genpassframe, text="Special character", variable=special_selected_var).grid(row=1, column=2, columnspan=2, pady=10)
    ctk.CTkCheckBox(genpassframe, text="Upper case character", variable=upper_selected_var).grid(row=2, column=1, columnspan=2, pady=10)
    ctk.CTkCheckBox(genpassframe, text="Lower case character", variable=lower_selected_var).grid(row=2, column=2, columnspan=2, pady=10)
    # Display generated password (empty string initially)
    password_label = ctk.CTkLabel(genpassframe, text = "", font=("Arial", 20, "bold"))
    password_label.grid(row=6, column=1, columnspan=2)
    # Button to generate password
    password_btn = ctk.CTkButton(genpassframe, text="Generate", fg_color = user_colour, text_color=text_colour, command=genpass)
    password_btn.grid(row=5, column=1, columnspan=2, pady=10)
    
def show_passwords():
    # Show the frame    
    showpassframe.tkraise()

    # Clear existing widgets
    for widget in showpassframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    showpassframe.grid_rowconfigure((0, 4), weight=1)  
    showpassframe.grid_columnconfigure((0, 3), weight=1)

    # Checks if user is logged in or not
    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(showpassframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        credentials = []    # Initialise dictionary for credentials (used for sorting)
        def get_credentials():
            text = text_area.get("0.0", "end")  # get text from line 0 till the end
            if text:
                text_area.delete("0.0", "end")  # delete all text

            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            # Gathers all password credentials stored on users account
            cursor.execute("SELECT website, website_username, website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
            results = cursor.fetchall()
            conn.close()
            
            for website_db, username_db, pwd in results:
                # Decrypts and displays password credentials stored on users account

                f = Fernet(key)
                print(website_db, username_db, pwd)
                
                decrypted_website_db = f.decrypt(website_db)
                decrypted_website_db = (decrypted_website_db).decode('utf-8')
                
                decrypted_pwd = f.decrypt(pwd)
                decrypted_pwd = (decrypted_pwd).decode('utf-8')
                
                decrypted_username_db = f.decrypt(username_db)
                decrypted_username_db = (decrypted_username_db).decode('utf-8')
                
                credentials.append({"website": f"{decrypted_website_db}", "username": f"{decrypted_username_db}", "password": f"{decrypted_pwd}"})
                text_area.insert("end", f"Website: {decrypted_website_db}\nUsername: {decrypted_username_db}\nPassword: {decrypted_pwd}\n\n")
            text_area.configure(state="disabled")

        def sort():
            sort_choice = sort_var.get()    # Gets users choice on sorting
            def bubble_sort(data, key, reverse=False):
                # Bubble sort algorithm
                n = len(data)
                for i in range(n):
                    for j in range(0, n - i - 1):
                        a = data[j][key]
                        b = data[j + 1][key]

                        # Checks if user chose acending or decending order
                        if reverse:
                            condition = a < b
                        else:
                            condition = a > b

                        if condition:
                            data[j], data[j + 1] = data[j + 1], data[j]
            
            def display_credentials():
                text_area.configure(state="normal") # Make text box editable
                text_area.delete("1.0", "end")  # Clear textbox

                # Inserts credentials with new sort
                for cred in credentials:
                    text_area.insert("end", f"Website: {cred['website']}\n Username: {cred['username']}\n Password: {cred['password']}\n\n")

                text_area.configure(state="disabled")   # Make textbox uneditable

            # Acending by website
            if sort_choice == "Website (A–Z)":
                bubble_sort(credentials, "website")

            # Decending by website
            elif sort_choice == "Website (Z–A)":
                bubble_sort(credentials, "website", reverse=True)

            # Acending by username
            elif sort_choice == "Username (A–Z)":
                bubble_sort(credentials, "username")

            # Decending by username
            elif sort_choice == "Username (Z-A)":
                bubble_sort(credentials, "username", reverse=True)

            # Sort by length of password
            elif sort_choice == "Password Length":
                # Special case: sort by length
                n = len(credentials)
                for i in range(n):
                    for j in range(0, n - i - 1):
                        if len(credentials[j]["password"]) > len(credentials[j + 1]["password"]):
                            credentials[j], credentials[j + 1] = credentials[j + 1], credentials[j]

            display_credentials()

        def gettext():
            found = False
            choice = user_search.get()  # Stores user search request in identifier

            # Presence check
            if choice == "":
                messagebox.showwarning("Error", "User not enter data")
                return
            # Checks for tld in website
            if "." not in choice:
                messagebox.showwarning("Error", "Website must contain a TLD (e.g. .com)")
                return
            
            
            tld = choice.split(".")[-1] # Seperates tld from website input to check length is valid
            if len(tld) < 2:
                messagebox.showwarning("Error", "Website TLD is too short.")
                return
            text_area.configure(state="normal") # Makes textbox editable
            text_area.delete("0.0", "end")  # delete all text
            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            
            
            # Gathers all password credentials stored on users account
            cursor.execute("SELECT website, website_username, website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
            results = cursor.fetchall()
            conn.close()
            
            for website_db, username_db, pwd in results:
               
                # Decrypts and displays password credentials stored on users account
                f = Fernet(key)
                print(website_db, username_db, pwd)
                
                decrypted_website_db = f.decrypt(website_db)
                decrypted_website_db = (decrypted_website_db).decode('utf-8')
                
                decrypted_pwd = f.decrypt(pwd)
                decrypted_pwd = (decrypted_pwd).decode('utf-8')
                
                decrypted_username_db = f.decrypt(username_db)
                decrypted_username_db = (decrypted_username_db).decode('utf-8')
                # Displays onto text box if and only if the website matches to the users search request
                if (decrypted_website_db == choice.lower()):
                    text_area.insert("end", f"Website: {decrypted_website_db}\nUsername: {decrypted_username_db}\nPassword: {decrypted_pwd}\n\n")
                    found = True
            # Display error to user if not found
            if found == False:
                messagebox.showerror("error", "Searched item not stored on your account")
                return
            text_area.configure(state="disabled")   # Make textbox uneditable

        # Initialise area where all password credentials will be diplayed  
        text_area = ctk.CTkTextbox(showpassframe, width=80, height=20)
        text_area.grid(row=0, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

        # Submit button
        ctk.CTkButton(showpassframe, command=gettext, fg_color = user_colour, text_color=text_colour, text="Submit", width=39).grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        
        # Entry box for user to search for website credentials
        user_search = ctk.CTkEntry(showpassframe, placeholder_text="Search website credentials", width=39)
        user_search.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        sort_var = ctk.StringVar(value="Website (A–Z)") # Identifier to initialise type of sort
       
        # Option menu for sort algorithms
        sort_menu = ctk.CTkOptionMenu(showpassframe, values = ["Website (A–Z)", "Website (Z–A)", "Username (A–Z)", "Username (Z-A)", "Password Length"], variable=sort_var, command=lambda _: sort())
        sort_menu.grid(row=1, column=2, columnspan=4, pady=10)
       
        # Display website credentials
        get_credentials()


def add_password():
    # Show the frame    
    addpassframe.tkraise()
    # Clear existing widgets
    for widget in addpassframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    addpassframe.grid_rowconfigure((0, 4), weight=1)  
    addpassframe.grid_columnconfigure((0, 3), weight=1)

    def submit_add_pass():
        # Gets user input for credentials and stores into identifier
        website = website_e.get()
        website_user = website_user_e.get()
        website_pass = website_pass_e.get()

        # Presence check
        if not website or not website_user or not website_pass:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return
        #Checks length of website, username and password
        if (len(website) < 7 or len(website) > 20):
            messagebox.showwarning("Error", "Invalid intput, Website too short or too long")
            return
        if (len(website_user) < 6 or len(website_user) >20):
            messagebox.showwarning("Error", "Invalid intput, Username too short or too long")
            return
        if (len(website_pass) < 6 or len(website_pass) >20):
            messagebox.showwarning("Error", "Invalid intput, Password too short or too long")
            return
        # Checks for spcaes
        if " " in website:
            messagebox.showwarning("Error", "Website must not contain spaces")
            return
        
        if " " in website_user:
            messagebox.showwarning("Error", "Username must not contain spaces")
            return
        
        if " " in website_pass:
            messagebox.showwarning("Error", "Password must not contain spaces")
            return
        # Checks for tld in website
        if "." not in website:
            messagebox.showwarning("Error", "Website must contain a TLD (e.g. .com)")
            return
        
        tld = website.split(".")[-1] # Seperates tld from website input to check length is valid
        if len(tld) < 2:
            messagebox.showwarning("Error", "Website TLD is too short.")
            return
        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()

        # Selects user id from database
        cursor.execute("SELECT id FROM users WHERE username = ?", (signed_in,))
        result = cursor.fetchone()

        if result:

            user_id = result[0]

            f = Fernet(key)
            website_lower = website.lower()

            # Get all encrypted websites for this user
            cursor.execute("SELECT website FROM logins WHERE user_id = ?", (user_id,))
            existing_websites = cursor.fetchall()  # list of tuples

            # Decrypt each and compare
            duplicate_found = False
            for (enc_website,) in existing_websites:
                try:
                    decrypted = f.decrypt(enc_website).decode('utf-8')
                except Exception as e:
                    continue  # skip any entries that can't be decrypted
                if decrypted == website_lower:
                    duplicate_found = True
                    break

            if duplicate_found:
                # Error message if user has duplicates
                messagebox.showerror("Duplicate", f"A password for '{website}' already exists.")
            else:
                # Encrypts credentials and stores them into database
                f = Fernet(key)
                website = website.lower()
                website = bytes(website, 'utf-8')
                encrypted_website = f.encrypt(website)
                website_user = bytes(website_user, 'utf-8')
                encrypted_website_user = f.encrypt(website_user)
                website_pass = bytes(website_pass, 'utf-8')
                encrypted_website_pass = f.encrypt(website_pass)
                cursor.execute(
                    "INSERT INTO logins (user_id, website, website_username, website_password) VALUES (?, ?, ?, ?)",
                    (user_id, encrypted_website, encrypted_website_user, encrypted_website_pass)
                )
                conn.commit()
                # Success message
                messagebox.showinfo("Success", "Password saved successfully!")
        else:
            messagebox.showerror("Error", "No signed-in user found.")

        conn.close()

    # Checks if user is logged in
    if signed_in == "Not Signed In":
        signed_in_error_label = ctk.CTkLabel(addpassframe, text="You are not signed in, please sign in")
        signed_in_error_label.grid(row=0, column=1, columnspan=2)
    else:
        
        # Text for instruction
        ctk.CTkLabel(addpassframe, text=f"You are currently adding password credentials to the user: {signed_in}").grid(row=0, column=1, columnspan=2, padx=10, pady=5)
        ctk.CTkLabel(addpassframe, text="Website:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
        ctk.CTkLabel(addpassframe, text="Website Username:").grid(row=2, column=1, sticky="e", padx=10, pady=5)
        ctk.CTkLabel(addpassframe, text="Website Password:").grid(row=3, column=1, sticky="e", padx=10, pady=5)

        # Entry boxes for credentials to add
        website_e = ctk.CTkEntry(addpassframe, placeholder_text="Enter a website e.g 'google.com' ", width=200)
        website_user_e = ctk.CTkEntry(addpassframe, placeholder_text="Enter a username", width=200)
        website_pass_e = ctk.CTkEntry(addpassframe, placeholder_text="Enter a password", width=200)

        website_e.grid(row=1, column=2, padx=10, pady=5, sticky="w")
        website_user_e.grid(row=2, column=2, padx=10, pady=5, sticky="w")
        website_pass_e.grid(row=3, column=2, padx=10, pady=5, sticky="w")

    # Submit button
    ctk.CTkButton(addpassframe, text="Submit", fg_color = user_colour, text_color=text_colour, command=submit_add_pass).grid(row=4, column=1, columnspan=2, pady=10)

def password_strength():
    # Show the frame    
    strengthframe.tkraise()
    # Clear existing widgets
    for widget in strengthframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    strengthframe.grid_rowconfigure((0, 4), weight=1)  
    strengthframe.grid_columnconfigure((0, 3), weight=1)

    error_label = ctk.CTkLabel(strengthframe, text="")
    error_label.grid(row=4, column=1, columnspan=2, padx=10, pady=5)

    def strengthcheck():
        # Initialise counts, rating and errors
        Errors = []
        u_char = 0
        l_char = 0
        s_char = 0
        nums = 0
        length = 0
        rating = 10
        def get_meter_image(strength):
            # gets gauge image depending on score/rating given
            if strength <= 20:
                return "assets/meter_20.png"
            elif strength <= 40:
                return "assets/meter_40.png"
            elif strength <= 60:
                return "assets/meter_60.png"
            elif strength <= 80:
                return "assets/meter_80.png"
            else:
                return "assets/meter_100.png"

        def show_strength_meter(parent, strength):
            # Remove old meter
            if hasattr(parent, "meter_label"):
                parent.meter_label.destroy()

            # Gets image for rating
            img_path = get_meter_image(strength)

            img = Image.open(img_path)
            img = img.resize((200, 200), Image.LANCZOS)

            tk_img = ImageTk.PhotoImage(img)

            # Display gauge meter rating for strength
            label = ctk.CTkLabel(parent, image=tk_img, text="")
            label.image = tk_img  # prevent garbage collection
            label.grid(row=6, column=1, columnspan=2, pady=10)

            parent.meter_label = label

        password = password_e.get() # Store user input in identifier

        length = len(password)  # Gets length of password
        # Presence check
        if not password:
            error_label.configure(text="Password field cannot be empty.")
            return
        # Checks length
        elif (length < 6):
            Errors.append("Password must be at least 6 characters long!\n")
        else:
            # Iterates through password and checks if it is either upper case , lower case, special character or digit
            for i in range(0, length):
                if (password[i].isupper()):
                    u_char += 1
                elif (password[i].islower()):
                    l_char += 1
                elif (password[i].isdigit()):
                    nums +=1
                else:
                    s_char += 1

        # If user has all then says rating is 100% strong
        if (u_char != 0 and l_char != 0 and nums != 0 and s_char != 0):
            if (length >= 8):
                Errors.append("The strength of password is strong.\n")
                rating = 10
            else:
                rating -= 2
        else:
            # If user is missing a character type, displays what is is missing and decreases rating by 20%
            if (u_char == 0):
                Errors.append("Password must contain at least one uppercase character!\n")
                rating -= 2
            if (l_char == 0):
                Errors.append("Password must contain at least one lowercase character!\n")
                rating -= 2
            if (s_char == 0):
                Errors.append("Password must contain at least one special character!\n")
                rating -= 2
            if (nums == 0):
                Errors.append("Password must contain at least one digit\n")
                rating -= 2
        
        print(rating*10)
        rating = rating * 10
        # Display what input is missing
        error_label.configure(text="".join(Errors))

        # Display strength
        ctk.CTkLabel(strengthframe, text=f"Your password is {rating}% strong").grid(row=5, column=1, columnspan=2, padx=10, pady=5)
        show_strength_meter(strengthframe, rating)


    # Text for instruction       
    ctk.CTkLabel(strengthframe, text="Please type or select the password you want to get strength checked:").grid(row=0, column=1, columnspan=2, padx=10, pady=5)



    if signed_in != "Not Signed In":
        
        def on_select(choice):
            # gets user choice and selects password from choice in database
            encrypted_website = website_map[choice]
            conn = sqlite3.connect("password_manager.db")
            cursor = conn.cursor()
            cursor.execute("SELECT website_password FROM logins JOIN users ON logins.user_id = users.id WHERE users.username = ? AND logins.website = ?", (signed_in, encrypted_website))
            web_pass = cursor.fetchone()
            conn.close()
            encrypted_value = web_pass[0]
            if web_pass:
                # Ensure bytes for Fernet
                if isinstance(encrypted_value, str):
                    encrypted_value = encrypted_value.encode("utf-8")

                # Decrypt from bytes to string
                decrypted_string = f.decrypt(encrypted_value).decode("utf-8")

                # Insert STRING into entry
                password_e.delete(0, "end")
                password_e.insert(0, decrypted_string)
                


            
        # Selects all websites stored on database for user and stores in dictionary
        conn = sqlite3.connect("password_manager.db")
        cursor = conn.cursor()
        cursor.execute("SELECT website from logins JOIN users ON logins.user_id = users.id WHERE users.username = ?", (signed_in,))
        s_websites = [row[0] for row in cursor.fetchall()]
        conn.close()
        f = Fernet(key)
        website_map = {}  # Map the websites stored

        for encrypted_web in s_websites:
            # Add decrypted values onto map
            decrypted = f.decrypt(encrypted_web).decode("utf-8")
            website_map[decrypted] = encrypted_web

        # Combo box for user to select website if they are logged in
        combo = ctk.CTkComboBox(strengthframe, values=list(website_map.keys()), command=on_select)
        combo.grid(row=1, column=1, sticky="e", padx=10, pady=5)
    
    # Entry box to enter password to get strength checked
    password_e = ctk.CTkEntry(strengthframe, placeholder_text="Enter a password", width=200)
    password_e.grid(row=2,  column=1, columnspan=2, padx=10, pady=5)


    # Submit button
    ctk.CTkButton(strengthframe, text="Submit", fg_color = user_colour, text_color=text_colour, command=strengthcheck).grid(row=3, column=1, columnspan=2, pady=10)

def login_or_register():
     # Show the frame    
    l_or_rframe.tkraise()
    # Clear existing widgets
    for widget in l_or_rframe.winfo_children():
        widget.destroy()
    # Configure rows and columns for layout
    l_or_rframe.grid_rowconfigure((0, 3, 4), weight=1)  
    l_or_rframe.grid_columnconfigure((0, 3), weight=1) 

    # Display button to log in and register
    ctk.CTkButton(l_or_rframe, text="Sign In", width=170, height=40, fg_color = user_colour, text_color=text_colour, command=open_signin).grid(row=1, column=1, columnspan=2, padx=10, pady=10, sticky="ew")
    ctk.CTkLabel(l_or_rframe, text="If you don't have a account, please register below").grid(row=2, column=1, columnspan=2, padx=10, pady=10, sticky="ew")
    ctk.CTkButton(l_or_rframe, text="Register", width=170, height=40, fg_color = user_colour, text_color=text_colour, command=open_signup).grid(row=3, column=1, columnspan=2, padx=10, pady=10, sticky="ew")

def setup_database():
    conn = sqlite3.connect('password_manager.db')
    cursor = conn.cursor()

    # Users table for sign up
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_db TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            touchid_enabled INTEGER DEFAULT 0,
            text_choice TEXT NOT NULL,
            colour_choice TEXT NOT NULL
                   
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
    # Show the frame    
    signupframe.tkraise()
    # Clear existing widgets
    for widget in signupframe.winfo_children():
        widget.destroy()
    # Configure rows and columns for layout
    signupframe.grid_rowconfigure((0, 4), weight=1)
    signupframe.grid_columnconfigure((0, 3), weight=1)

    def toggleentry():
        # Mask password entry box if user clicks button
        if e_pass.cget("show") == "":
            e_pass.configure(show="●")
            togglebtn.configure(text="show")
        else:
            e_pass.configure(show="")
            togglebtn.configure(text="hide")



    # Text for instruction
    ctk.CTkLabel(signupframe, text="Name:").grid(row=1, column=1, sticky="e", padx=10, pady=5)
    ctk.CTkLabel(signupframe, text="Username:").grid(row=2, column=1, sticky="e", padx=10, pady=5)
    ctk.CTkLabel(signupframe, text="Password:").grid(row=3, column=1, sticky="e", padx=10, pady=5)
    ctk.CTkLabel(signupframe, text="Email:").grid(row=4, column=1, sticky="e", padx=10, pady=5)


    # Entry boxes for inputting credentials
    e_name = ctk.CTkEntry(signupframe, placeholder_text="Enter your name", width=200)
    e_user = ctk.CTkEntry(signupframe, placeholder_text="Enter a username", width=200)
    e_pass = ctk.CTkEntry(signupframe, show="●", placeholder_text="Enter a password", width=200)
    e_email = ctk.CTkEntry(signupframe, placeholder_text="Enter a email", width=200)



    e_name.grid(row=1, column=2, padx=10, pady=5, sticky="w")
    e_user.grid(row=2, column=2, padx=10, pady=5, sticky="w")
    e_pass.grid(row=3, column=2, padx=10, pady=5, sticky="w")
    e_email.grid(row=4, column=2, padx=10, pady=5, sticky="w")

    # Toggle mask button for password entry box
    togglebtn = ctk.CTkButton(signupframe, text="show", fg_color = user_colour, text_color=text_colour, command=toggleentry, width=60)
    togglebtn.grid(row=3, column=3, padx=10, pady=5, sticky="w")
                          
    def Submit_signup():
        # Gets user input for credentials and stores into identifier
        name = e_name.get()
        username = e_user.get()
        email = e_email.get()
        password = e_pass.get()

        # Initialise checks for character types

        upper_char = False
        lower_char = False
        digit_char = False
        special_char = False

        # Presence check
        if not username or not email or not password or not name:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return

        #Checks length of username and password
        if (len(username) <= 5 or len(username) >=12):
            messagebox.showwarning("Error", "Invalid intput, Username too short or too long")
            return
        if (len(password) <= 6 or len(password) >=20):
            messagebox.showwarning("Error", "Invalid intput, Password too short or too long")
            return
 
        # Checks for lower case, upper case, digits and special characters
        for x in password:
            if x.islower():
                lower_char = True
            if x.isdigit():
                digit_char = True
            if x.isupper():
                upper_char = True
            if not(x.isalnum()):
                special_char = True
        # Display error message depending on what is missing
                
        if upper_char != True:
            messagebox.showwarning("Error", "Invalid intput, Password needs at least one upper case letter")
            
        if lower_char != True:
            messagebox.showwarning("Error", "Invalid intput, Password needs at least one lower case letter")         
            
        if digit_char != True:
            messagebox.showwarning("Error", "Invalid intput, Password needs at least one digit")
            
        if special_char != True:
            messagebox.showwarning("Error", "Invalid intput, Password needs at least one  special character")
                    
        # Checks for @ and . in email
        if "." not in email and "@" not in email:
            messagebox.showwarning("Error", "Email must be valid")
            return
        
        tld = email.split(".")[-1] # Seperates tld from email input to check length is valid
        if len(tld) < 2:
            messagebox.showwarning("Error", "Email TLD is too short.")
            return                
                    

        # if user pass all checks
        if (upper_char == True) and (lower_char == True) and (digit_char == True) and (special_char == True):
            # Opens database and selects username if it exists
            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()

            if result:
                # error message if username already exists
                messagebox.showerror("Error", "Username already exists.")
                conn.close()
                return
            def save_cred():
                global text_colour, user_colour
               
               
                # Hash user password and saves onto database
                hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
                cursor.execute("INSERT INTO users (name, username, password_db, email, text_choice, colour_choice) VALUES (?, ?, ?, ?, ?, ?)", (name, username, hashed_pw, email, text_colour, user_colour))
                conn.commit()
                conn.close()
            def send_confirmation():
               
                # Sends welcome email to user
                s = smtplib.SMTP("smtp.gmail.com", 587)
                s.starttls()
                s.login("iqraamcode@gmail.com", "suvz aqze hlxj clwz")

                msg = EmailMessage()
                msg["Subject"] = "User Credentials"
                msg["From"] = "iqraamcode@gmail.com"
                msg["To"] = email

                msg.set_content(f"Welcome {name}, here are your account details,\n\nUsername = {username}\nPassword = {password}\nRegistered email = {email}\n\nPlease take note of this for future use" + f"\n{img_dark_logo_icon}")

                s.send_message(msg)

                messagebox.showinfo("success", "sign up successful, please log in")
                signupframe.destroy()
            def submit_otp():
                def resend():
                    # Resends another generated OTP to users email
                    global otp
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
                    messagebox.showinfo("success", "New otp sent to your email")
                # Checks validation of otp and checks if it is correct
                if (len(e_otp.get()) < 0 or len(e_otp.get()) > 6):
                    messagebox.showerror("Error", "Invalid OTP, try again.")
                if e_otp.get() == otp:
                    signed_in = username
                    messagebox.showinfo("Success", " correct OTP ")
                    # Saves credentials and sends confirmation email if it is correct
                    save_cred()
                    send_confirmation()

                else:
                    # Error message
                    messagebox.showerror("Error", "Invalid OTP, try again.")
                    ctk.CTkButton(signinframe, text="Resend", fg_color = user_colour, text_color=text_colour, command=resend).grid(row=6, column=1, columnspan=2, pady=10)
                    return

            global otp
            otp = ""
            # Generates a OTP and sends to user email
            for x in range(6):
                otp += str(random.randint(0,9))

            print(otp)

            s = smtplib.SMTP("smtp.gmail.com", 587)
            s.starttls()
            s.login("iqraamcode@gmail.com", "suvz aqze hlxj clwz")

            msg = EmailMessage()
            msg["Subject"] = "OTP Verification"
            msg["From"] = "iqraamcode@gmail.com"
            msg["To"] = email

            msg.set_content("Your otp is " + otp + f"\n{img_dark_logo_icon}")

            s.send_message(msg)

            # Entry box to enter OTP
            e_otp = ctk.CTkEntry(signupframe, placeholder_text="Enter OTP", width=200)
            e_otp.grid(row=6, column=1, columnspan=2, pady=5)

            ctk.CTkLabel(signupframe, text=f"Enter your OTP code sent to {email}").grid(row=5,column=1, columnspan=2)
            # Submit OTP button
            ctk.CTkButton(signupframe, text="Submit OTP", fg_color = user_colour, text_color=text_colour, command=submit_otp).grid(row=7, column=1, columnspan=2, pady=10)

    # Submit buttom
    ctk.CTkButton(signupframe, text="Submit", fg_color = user_colour, text_color=text_colour, command=Submit_signup).grid(row=5, column=1, columnspan=2, pady=10)

        

def open_signin():
     # Show the frame       
    signinframe.tkraise()
    # Clear existing widgets
    for widget in signinframe.winfo_children():
        widget.destroy()

    # Configure rows and columns for layout
    signinframe.grid_rowconfigure((0, 4), weight=1)
    signinframe.grid_columnconfigure((0, 3), weight=1)

    def toggleentry():
        # Mask password entry box if user clicks button
        if e_pass.cget("show") == "":
            e_pass.configure(show="●")
            togglebtn.configure(text="show")
        else:
            e_pass.configure(show="")
            togglebtn.configure(text="hide")
    # Display text for instruction and entry boxes for credentials       
    ctk.CTkLabel(signinframe, text="Username: ").grid(row=0, column=1, sticky="e", padx=10, pady=5)
    e_user = ctk.CTkEntry(signinframe, placeholder_text="Enter your username", width=200)
    e_user.grid(row=0, column=2, padx=10, pady=5)

    ctk.CTkLabel(signinframe, text="Password: ").grid(row=1, column=1, sticky="e", padx=10, pady=5)
    e_pass = ctk.CTkEntry(signinframe, show="●", placeholder_text="Enter your password", width=200)
    e_pass.grid(row=1, column=2, padx=10, pady=5)

    # Toggle mask for password entry box
    togglebtn = ctk.CTkButton(signinframe, fg_color = user_colour, text_color=text_colour, text="show", command=toggleentry, width=60)
    togglebtn.grid(row=1, column=3, padx=10, pady=5, sticky="w")

    def Submit_signin():
        global m_password
        global m_user
        global username
        global attempts
        global seconds
        global key
        # Store user input into identifier
        username = e_user.get()
        password = e_pass.get()

        def Submit_otp():
            global signed_in
            global text_colour
            global user_colour

            def resend():
                # Resends another generated OTP to users email
                global otp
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
                messagebox.showinfo("success", "New otp sent to your email")
            # Checks if user has touch id enabled
            conn = sqlite3.connect('password_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT touchid_enabled FROM users WHERE username=?", (username,))
            result = cursor.fetchone()
            # Checks length of OTP input, display error is it is not right length
            if (len(e_otp.get()) != 6):
                messagebox.showerror("Error", "Invalid OTP, try again.")
            
            # Checks if OTP input is correct
            if e_otp.get() == otp:
                
                signed_in = username
                # Success message
                userlabel.configure(text=f"Signed in as: {signed_in}")
                messagebox.showinfo("Success", "Successfully logged in")
               
                # Changes colour of buttons to user preference saved on database
                cursor = conn.cursor()
                cursor.execute("SELECT text_choice, colour_choice FROM users WHERE username=?", (username,))
                db_text_choice, db_colour_choice = cursor.fetchone()
               
                text_colour = db_text_choice
                user_colour = db_colour_choice
                
                for b in buttons:
                    b.configure(fg_color = user_colour, text_color=text_colour)

            else:
                # Error message
                messagebox.showerror("Error", "Invalid OTP, try again.")
                ctk.CTkButton(signinframe, text="Resend", fg_color = user_colour, text_color=text_colour, command=resend).grid(row=7, column=1, columnspan=2, pady=10)
                return
            
            if result and result[0] == 1:  
              
                try:
                    # Authenticate user by using Touch ID
                    if not touchid.authenticate("Confirm with Touch ID to finish login"):
                        # Error message if failed
                        messagebox.showerror("Error", "Touch ID failed or cancelled.")
                        conn.close()
                        return
              
              
                except Exception as e:
                    messagebox.showerror("Touch ID Error", str(e))
                    conn.close()
                    return
                    


            def toggle_touchid():
                # Toggles check box for allowing user to select if they want to enable touch ID
                new_value = 1 if touchid_var.get() else 0
                conn = sqlite3.connect('password_manager.db')
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET touchid_enabled=? WHERE username=?", (new_value, username))
                conn.commit()
                if new_value == 1:
                    messagebox.showinfo("Touch ID", "Touch ID enabled for your account.")
                else:
                    messagebox.showinfo("Touch ID", "Touch ID disabled for your account.")

            touchid_var = ctk.IntVar(value=0)
            if result: 
                touchid_var.set(result[0])    

            # Checkbox for selecting if user wants to enable touch id
            ctk.CTkCheckBox(signinframe, text="Enable Touch ID for this account", variable=touchid_var, command=toggle_touchid).grid(row=6, column=1, columnspan=2, pady=10)
            conn.close()


        # Presence check
        if not username or not password:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return
       
       
        #Checks length of username and password
        if (len(username) < 5 or len(username) > 12):
            messagebox.showwarning("Error", "Invalid intput")

        if (len(password) < 6 or len(password) > 20):
            messagebox.showwarning("Error", "Invalid intput")


        # Selects user password from database
        conn = sqlite3.connect('password_manager.db')
        cursor = conn.cursor()
        cursor.execute("SELECT password_db FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()

        if not result:
            # Error message if not found
            messagebox.showwarning("Error", "Username not found")
            conn.close()
            return
        
        stored_hash = result[0]
        # Encodes stored password if it is string
        if isinstance(stored_hash, str):  
            stored_hash = stored_hash.encode()
        lockedout_label = ctk.CTkLabel(signinframe, text="")
        lockedout_label.grid(row=4,column=1, columnspan=2)    
        if attempts != 0:
            
            # Checks if hashed password input is correct 
            if not bcrypt.checkpw(password.encode(), stored_hash):
                # If wrong, display error message and reduce attempts allowed by one
                messagebox.showwarning("Error", f"Wrong password entered, Attempts left: {attempts}")
                conn.close()
                attempts -= 1
                return
        else:
            def lockuser():
                global seconds, attempts
                # If user has no more attempts, locks them out for 3 minuites
                # hides button so user can't submit while lockout is happening
                submit_btn.grid_remove()
                if seconds != 0:
                    lockedout_label.configure(text=f"Time left until you can try again {seconds}")
                    print(seconds)  #banned from entering passwords for 3 minuites
                    seconds -= 1
                    signinframe.after(1000, lockuser)
                else:
                    # Reinitialise attempts, seconds and reopens login page
                    attempts = 5
                    seconds = 180
                    open_signin()
            lockuser()
            return
            
        # Selects email from users stored credentials 
        cursor.execute("SELECT id, email FROM users WHERE username = ?", (username,))
        result_2 = cursor.fetchone()
        conn.close()
        m_password = password
        m_user = username
        # Derives encryption key from user master password
        password_key = bytes(password, "utf-8")

        # Makes encryption key
        salt = b"m1oPwOfs9rwh430wLlRmjg=="  # Fixed salt
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100_000,
        )
        key = urlsafe_b64encode(kdf.derive(password_key))
        
        if result_2:

            global otp
            messagebox.showinfo("Welcome", f"Signed in as {username}")
            userid, user_email = result_2
            # Generates OTP and sends to user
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

            # Entry box for entering OTP
            e_otp = ctk.CTkEntry(signinframe, placeholder_text="Enter the OTP", width=200)
            e_otp.grid(row=4, column=1, columnspan=2, pady=5)

            # Submit OTP button
            ctk.CTkLabel(signinframe, text=f"Enter your OTP code sent to {user_email}").grid(row=3,column=1, columnspan=2)
            ctk.CTkButton(signinframe, text="Submit OTP", fg_color = user_colour, text_color=text_colour, command=Submit_otp).grid(row=5, column=1, columnspan=2, pady=10)
        else:
            messagebox.showerror("Error", "Username not found")

    # Submit button
    submit_btn = ctk.CTkButton(signinframe, text="Submit", fg_color = user_colour, text_color=text_colour, command=Submit_signin)
    submit_btn.grid(row=2, column=1, columnspan=2, pady=10)

def run():  # Main program
    # Makes all frames and icons global 
    global root, img_dark_logo_icon, logo_icon, gear_icon, mainframe, l_or_rframe, sideframe, signupframe, signinframe, userlabel, strengthframe, offline_mode, addpassframe, showpassframe, genpassframe, updatepassframe, updateusercredframe, deletepassframe, modeframe, usersettingframe, arrowbtn
    
    # Initialise root if GUI
    root = ctk.CTk()
    root.geometry("1200x750")
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(1, weight=1)
    root.title("Iqraam's password manager")

    # Set appearance of GUI
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    # Initialise frame for right side/main screen of GUI 
    mainframe = ctk.CTkFrame(root)
    mainframe.grid(row=0, column=1, sticky="nsew")
    mainframe.grid_rowconfigure(0, weight=1)
    mainframe.grid_columnconfigure(0, weight=1)

    # Initialise frame for side menu of GUI 
    sideframe = ctk.CTkFrame(root, width=275)
    sideframe.grid(row=0, column=0, sticky="ns")
    sideframe.grid_propagate(False)

    # Stores logo for dark mode of GUI
    img_dark_logo_icon = Image.open("assets/dark_mode_logo.png")
    img_dark_logo_icon = img_dark_logo_icon.resize((1000, 1000), Image.LANCZOS)
   
    # Stores logo for light mode of GUI
    img_light_logo_icon = Image.open("assets/light_mode_logo.png")
    img_light_logo_icon = img_light_logo_icon.resize((1000, 1000), Image.LANCZOS)
   
    # Stores icons of logo for different sizes into identifiers
    logo_icon = CTkImage(light_image=img_light_logo_icon, dark_image=img_dark_logo_icon, size=(45, 45))
    logo_icon2 = CTkImage(light_image=img_light_logo_icon, dark_image=img_dark_logo_icon, size=(350, 350))
    logo_icon3 = CTkImage(light_image=img_light_logo_icon, dark_image=img_dark_logo_icon, size=(130, 130))

    # Display logo
    ctk.CTkLabel(mainframe, image=logo_icon2, text="").grid(row=0, column=0, padx=5, pady=5, sticky="e")

    # Welcome page
    welcomeframe = ctk.CTkFrame(root)
    welcomeframe.grid(row=0, column=0, columnspan=2, sticky="nsew")

    # Displays logo
    ctk.CTkLabel(welcomeframe, image=logo_icon2, text="").pack()


    # Displays text
    ctk.CTkLabel(welcomeframe, text="Your secure vault for managing passwords",font=("Arial", 14), bg_color="white", text_color="gray").pack(pady=10)

    # Displays button to continue
    ctk.CTkButton(welcomeframe, text="Continue", width=20, height=2,command=welcomeframe.destroy).pack(pady=30)




    # Initialise all frames of system for different features    
    l_or_rframe = ctk.CTkFrame(mainframe, bg_color="white")
    l_or_rframe.grid(row=0, column=0, sticky="nsew")
    

    signupframe = ctk.CTkFrame(mainframe, bg_color="white")
    signupframe.grid(row=0, column=0, sticky="nsew")

    
    signinframe = ctk.CTkFrame(mainframe, bg_color="white")
    signinframe.grid(row=0, column=0, sticky="nsew")


    strengthframe = ctk.CTkFrame(mainframe, bg_color="white")
    strengthframe.grid(row=0, column=0, sticky="nsew")


    addpassframe = ctk.CTkFrame(mainframe, bg_color="white")
    addpassframe.grid(row=0, column=0, sticky="nsew")


    showpassframe = ctk.CTkFrame(mainframe, bg_color="white")
    showpassframe.grid(row=0, column=0, sticky="nsew")

    
    genpassframe = ctk.CTkFrame(mainframe, bg_color="white")
    genpassframe.grid(row=0, column=0, sticky="nsew")


    updatepassframe = ctk.CTkFrame(mainframe, bg_color="white")
    updatepassframe.grid(row=0, column=0, sticky="nsew")


    updateusercredframe = ctk.CTkFrame(mainframe, bg_color="white")
    updateusercredframe.grid(row=0, column=0, sticky="nsew")


    deletepassframe = ctk.CTkFrame(mainframe, bg_color="white")
    deletepassframe.grid(row=0, column=0, sticky="nsew")

    modeframe = ctk.CTkFrame(mainframe, bg_color="white")
    modeframe.grid(row=0, column=0, sticky="nsew")

    usersettingframe = ctk.CTkFrame(mainframe, bg_color="white")
    usersettingframe.grid(row=0, column=0, sticky="nsew")


    offline_mode = ctk.CTkFrame(mainframe, bg_color="white")
    offline_mode.grid(row=0, column=0, sticky="nsew")

    
    userlabel = ctk.CTkLabel(sideframe, text=signed_in)
    userlabel.grid(row=0, column=0, sticky="we", padx=5, pady=5)



    # Stores all icons/images for buttons into identifiers
    img_gear = Image.open("assets/gear2.png")
    img_gear = img_gear.resize((45, 45), Image.LANCZOS)
    gear_icon = CTkImage(light_image=img_gear, dark_image=img_gear, size=(45, 45))



    img_user_icon = Image.open("assets/users2.png")
    img_user_icon = img_user_icon.resize((45, 45), Image.LANCZOS)
    user_icon = CTkImage(light_image=img_user_icon, dark_image=img_user_icon, size=(45, 45))



    img_update_icon = Image.open("assets/update.png")
    img_update_icon = img_update_icon.resize((45, 45), Image.LANCZOS)
    update_icon = CTkImage(light_image=img_update_icon, dark_image=img_update_icon, size=(45, 45))



    img_delete_icon = Image.open("assets/delete.png")
    delete_icon = CTkImage(light_image=img_delete_icon, dark_image=img_delete_icon, size=(45, 45))



    img_add_icon = Image.open("assets/add.png")
    img_add_icon = img_add_icon.resize((45, 45), Image.LANCZOS)
    add_icon = CTkImage(light_image=img_add_icon, dark_image=img_add_icon, size=(45, 45))



    img_show_icon = Image.open("assets/show.png")
    img_show_icon = img_show_icon.resize((45, 45), Image.LANCZOS)
    show_icon = CTkImage(light_image=img_show_icon, dark_image=img_show_icon, size=(45, 45))

    

    img_key_icon = Image.open("assets/key.png")
    img_key_icon = img_key_icon.resize((45, 45), Image.LANCZOS)
    key_icon = CTkImage(light_image=img_key_icon, dark_image=img_key_icon, size=(45, 45))
    


    img_generate_icon = Image.open("assets/generate.png")
    img_generate_icon = img_generate_icon.resize((45, 45), Image.LANCZOS)
    generate_icon = CTkImage(light_image=img_generate_icon, dark_image=img_generate_icon, size=(45, 45))


    img_threedots_icon = Image.open("assets/threedots.png")
    img_threedots_icon = img_threedots_icon.resize((45, 45), Image.LANCZOS)
    threedots_icon = CTkImage(light_image=img_threedots_icon, dark_image=img_threedots_icon, size=(45, 45))




    # Display logo into side meny
    ctk.CTkLabel(sideframe, image=logo_icon3, text="").grid(row=1, column=0)

    # Open login/registration choice page
    login_or_register()

    # Displays all buttons for side menu
    lr_btn = ctk.CTkButton(sideframe, text="sign in", image=user_icon, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30, command=login_or_register)
    lr_btn.grid(row=2, column=0, padx=5, pady=5, sticky="we")
    buttons.append(lr_btn)

    strength_btn = ctk.CTkButton(sideframe, text="Password Strength", image=key_icon, command=password_strength, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    strength_btn.grid(row=4, column=0, sticky="we", padx=5, pady=5)
    buttons.append(strength_btn)

    addpass_btn = ctk.CTkButton(sideframe, text="Add password", image=add_icon, command=add_password, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    addpass_btn.grid(row=5, column=0, sticky="we", padx=5, pady=5)
    buttons.append(addpass_btn)

    showpass_btn = ctk.CTkButton(sideframe, text="show passwords", image=show_icon, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30, command=show_passwords)
    showpass_btn.grid(row=6, column=0, sticky="we", padx=5, pady=5)
    buttons.append(showpass_btn)

    genpass_btn = ctk.CTkButton(sideframe, text="Generate password", image=generate_icon, command=generate_password, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    genpass_btn.grid(row=8, column=0, sticky="we", padx=5, pady=5)
    buttons.append(genpass_btn)

    updatepass_btn = ctk.CTkButton(sideframe, text="update passwords", image=update_icon, command=update_passwords, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    updatepass_btn.grid(row=7, column=0, sticky="we", padx=5, pady=5)
    buttons.append(updatepass_btn)


    deletepass_btn = ctk.CTkButton(sideframe, text="Delete passwords", image=delete_icon, command=delete_pass, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    deletepass_btn.grid(row=9, column=0, sticky="we", padx=5, pady=5)
    buttons.append(deletepass_btn)



    settingbtn = ctk.CTkButton(sideframe, text="Settings", command=user_settings, image=threedots_icon, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    settingbtn.grid(row=11, column=0, sticky="we", padx=5, pady=5)
    buttons.append(settingbtn)


    arrowbtn = ctk.CTkButton(sideframe, text=c_a, command=framechange, font=("Arial", 15, "bold"), border_width=0, compound="left", width=260, height=30)
    arrowbtn.grid(row=12, column=0, sticky="we", padx=5, pady=5)
    buttons.append(arrowbtn)

    # Binds user input for auto lock function

    root.bind_all("<Any-KeyPress>", reset_timer)

    root.bind_all("<Any-Button>", reset_timer)
    
    root.bind_all("<Motion>", reset_timer)

    # Checks if user is inactive
    check_inactivity()
    root.mainloop()




# Starts main program
if __name__ == "__main__":

    setup_database()

    run()
