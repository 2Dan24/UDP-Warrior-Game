from socket import *
from prettytable import PrettyTable
import pickle
from PIL import Image
from io import BytesIO
import dill

serverName = 'localhost'
serverPort = 12000
clientSocket = socket(AF_INET, SOCK_DGRAM)
print("Please login")

#Table that stores all the stats about a warrior
client_table = PrettyTable(["User", "Lives Left", 
                            "Sword Strength", 
                            "Shield Strength", 
                            "Healing Potion Strength",
                            "Slaying Potion Strength"])
#Variable that holds the current user of the client
current_user = ""

#Function that takes in user input for a username and password, stores the username in current_user variable
#and returns a list that is sent to the server
def warrior_login():
    login_user = input('Enter your username (A, B, C, or D):').upper()
    while login_user not in ('A', 'B', 'C', 'D'):
        retry = input("Username has to be A, B, C, or D. :")
        login_user = retry

    login_pass = input('Enter your password:').upper()

    global current_user
    current_user = login_user

    print("Server verifying login credentials...\n ")

    return [login_user, login_pass]

#Function that asks the user if they would like to upload an avatar if they have more than 0 lives.
#If they choose not to upload an avatar then a default avatar gets uploaded
def upload_avatar():
    buf = BytesIO()
    if lives_left != "Game Over":
        question = input("\nWould you like to upload an avatar? (y/n):").lower()
        while question not in ("y", "n"):
            question = input("Must enter y or n:").lower()

        if question == 'y':
            avatar = Image.open(input("Please enter the file path for the image to use as your avatar (.jpg) without the single quotes ( ' ' ) :"))
            avatar = avatar.resize((200, 200))
            avatar.save(buf,format='JPEG', quality = 50, optimize = True)
            avatar_bytes = buf.getvalue()
            return avatar_bytes
        if question == 'n':
            default_pic = Image.open('/Users/daniel/Documents/CSUSM/CS 436/Python_Networking_Project/default.jpg')
            default_pic = default_pic.resize((200,200))
            default_pic.save(buf,format = 'JPEG', quality = 50, optimize = True)
            default_pic_bytes = buf.getvalue()
            return default_pic_bytes

#Function that tells the user to assign strengths to their items
#Params:read_created_warrior: Default warrior that gets created
def assign_strengths(read_created_warrior):
    if read_created_warrior.sword == -1:
        print("\nYou are given 10 strengths.")
        sword_strength = int(input("Enter the strength you want for your sword 0-3:"))
        while sword_strength not in (0, 1, 2, 3):
            sword_strength = int(input("Please enter 0, 1, 2 or 3:"))
        read_created_warrior.sword = sword_strength

        shield_strength = int(input("Enter the strength you want for your shield 0-3:"))
        while shield_strength not in (0, 1, 2, 3):
            shield_strength = int(input("Please enter 0, 1, 2 or 3:"))
        read_created_warrior.shield = shield_strength

        slaying_strength = int(input("Enter the strength you want for your slaying potion 0-3:"))
        while slaying_strength not in (0, 1, 2, 3):
            slaying_strength = int(input("Please enter 0, 1, 2 or 3:"))
        read_created_warrior.slaying_potion = slaying_strength

        healing_strength = int(input("Enter the strength you want for your healing potion 0-3:"))
        while healing_strength not in (0, 1, 2, 3):
            healing_strength = int(input("Please enter 0, 1, 2 or 3:"))
        read_created_warrior.healing_potion = healing_strength
        total_strength = sword_strength + shield_strength + slaying_strength + healing_strength

        #Resets the stats if they are > 10 or < 10 and recalls the function 
        if total_strength > 10 or total_strength < 10:
            print("\nThe total assigned strengths must be equal to 10. Please try again.")
            read_created_warrior.sword = -1
            read_created_warrior.shield = -1
            read_created_warrior.slaying_potion = -1
            read_created_warrior.healing_potion = -1

            assign_strengths(read_created_warrior)

#Function that makes a table that shows all the users currently in the game along with their stats
#Params:open_packed_user_info_table: Dictionary from the server that holds all the warrior stats
def make_table(open_packed_user_info_table):
    table = PrettyTable(["User", "Lives Left", "Sword Strength", "Shield Strength", "Healing Potion Strength",
                                     "Slaying Potion Strength"])
    for user, data in open_packed_user_info_table.items():
        table.add_row([user, 
                       data["Warrior Lives"], 
                       data["Sword Strength"], 
                       data["Shield Strength"],
                       data["Healing Potion"],
                       data["Slaying Potion"]])
    return table

#Function that only shows the users in the game
#Params:table:Dictionary from server that holds all warrior stats 
def see_users(table):
    other_users = PrettyTable(["User"])
    for user, data in table.items():
        if user == current_user:
            continue
        other_users.add_row([user])
    return other_users

while True:
    #Sending Username and Password input to server.
    user = warrior_login()
    clientSocket.sendto(pickle.dumps({"Username": user[0], "Password": user[1], "Action": "Login"}),(serverName, serverPort))

    #Receiving message if login was successful or not
    logging_on, serverAddress = clientSocket.recvfrom(2048)
    read_logging_on = logging_on.decode()

    if read_logging_on == "Successfully logged in.\n":
        break
    elif read_logging_on == "Username not available.":
        print("Username not available.")
        while True:
         retry = input("Try again with a different username (y/n):")
         if retry.lower() == 'y':
            break
         if retry.lower() == 'n':
            clientSocket.close()
            exit()
    elif read_logging_on == "Invalid Username or Password":
            print("Invalid Username or Password")
            while True:
                try_again = input("Password is incorrect: Select: (1) Try again, (2)  Quit:")
                if try_again == '1':
                    break
                if try_again == '2':
                    print("Goodbye")
                    clientSocket.close()
                    exit()

print(read_logging_on)

#Receiving default warrior from server
packed_warrior, serverAddress  = clientSocket.recvfrom(2048)
read_created_warrior = pickle.loads(packed_warrior)

#Receives if the game is over or a message about showing stats
live_count, serverAddress  = clientSocket.recvfrom(2048)
lives_left = live_count.decode()
print(lives_left)

#Receives the current default stats in a table
client_warrior, serverAddress = clientSocket.recvfrom(2048)
read_client_warrior = client_warrior.decode()
print(read_client_warrior)


#Getting users avatar and sending it to the server
client_avatar = upload_avatar()
clientSocket.sendto(client_avatar, (serverName, serverPort))

#Client assigns the stats to their warrior and stores the stats in a dictionary
assign_strengths(read_created_warrior)
client_table.add_row([user[0], read_created_warrior.warrior_lives, read_created_warrior.sword, read_created_warrior.shield, read_created_warrior.healing_potion, read_created_warrior.slaying_potion])
client_user_data = {
    "Warrior Lives": read_created_warrior.warrior_lives, 
    "Sword Strength": read_created_warrior.sword, 
    "Shield Strength": read_created_warrior.shield, 
    "Healing Potion": read_created_warrior.healing_potion,
    "Slaying Potion": read_created_warrior.slaying_potion}


print("\nHere are your updated Warrior stats.")
print(client_table)

#Sending dictionary of updated warrior stats to server
packed_client_user_data = pickle.dumps(client_user_data)
clientSocket.sendto(packed_client_user_data, (serverName, serverPort))

#Receiving dictionary of all current users in game
packed_user_info_table, serverAddress  = clientSocket.recvfrom(4096)
open_packed_user_info_table = dill.loads(packed_user_info_table)



if len(packed_user_info_table) > 2:
    while True:
        other_warriors = input("\nDo you want to see the other warriors? (y/n):").lower()
        if other_warriors == 'y':
            #Prints only the other users' name
            print(see_users(open_packed_user_info_table))
            battle = input("Who do you want to battle?").upper()
            item_decision = input("What item do you want to use? (1)Sword or (2)Slaying Potion:")
            #Sending battle request information to server
            clientSocket.sendto(pickle.dumps({"User": current_user, "Boss": battle, "Action" : "Battle", "Item of choice": item_decision}), (serverName, serverPort))
            #Receives the result of the battle from the server
            battle_result,serverAddress = clientSocket.recvfrom(4096)
            read_battle_result = battle_result.decode()
            #Receives updated table after battles from server
            packed_user_info_table, serverAddress  = clientSocket.recvfrom(4096)
            open_packed_user_info_table = dill.loads(packed_user_info_table)
            print(read_battle_result)
            others = input("Do you want to see the other user? (y/n):").lower()
            if others == 'y':
                #Prints all the info about other users
                print(make_table(open_packed_user_info_table))
        else:
            quit()

else:
    print("You are the only user logged in. Please wait.")