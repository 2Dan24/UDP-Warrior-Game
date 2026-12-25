from socket import *
from Warrior import Warrior
from prettytable import PrettyTable
from PIL import Image
import os
import pickle
from io import BytesIO
import dill

serverPort = 12000
serverSocket = socket(AF_INET, SOCK_DGRAM)
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
print('Booting up server..')
serverSocket.bind(('', serverPort))

#List of available login information
login_information = [['A', 'A'], ['B', 'B'], ['C', 'C'], ['D', 'D']]
#List of users that are currently logged in
logged_in_users = []
#Dictionary that holds all the information about all users in the game
user_info_table = {}
#List of confirmed fights between users
confirmed_fights = []

#Takes the input from read_client_login variable and checks to see if the username and password are valid for a user
#Params:read_client_login
def verify_warrior_login(read_client_login):
    for user in logged_in_users:
        if read_client_login["Username"] == user:
            not_available = "Username not available."
            return not_available
    for login in login_information:
        if [read_client_login["Username"], read_client_login["Password"]] == login:
            print("User " + read_client_login["Username"] + " has been logged in.\n")
            logged_in = "Successfully logged in.\n"
            logged_in_users.append(read_client_login["Username"])
            return logged_in

    if [read_client_login["Username"], read_client_login["Password"]] != login_information:
        oopsie = "Invalid Username or Password"
        return oopsie

    failed = "Login failed."
    return failed

#Creating a new warrior
#Params:logging_on
def create_warrior(logging_on):
    if logging_on == "Successfully logged in.\n":
        user = Warrior()
        return user

#Checking lives of a warrior
#Params:created_warrior
def check_lives(created_warrior):
    if created_warrior.warrior_lives == 0:
        game_over = "Game Over"
        return game_over
    show_stats = "Here are your current stats.\n"
    return show_stats

#Function that allows two users to battle and updates the warrior stats after a battle
#Params:read_battle_request
def battle(read_battle_request):
     username = read_battle_request["User"]
     bossname = read_battle_request["Boss"]
     if bossname not in user_info_table:
          return "No boss found"
     boss = user_info_table[bossname]
     user = user_info_table[username]

     if username not in logged_in_users:
        return "User is not logged in"
     if read_battle_request["Item of choice"] not in ('1', '2'):
          return "Enter 1 or 2"
     if username == bossname:
          return "You cannot fight yourself"
     if boss["Sword Strength"] < 0:
          return "This warrior is inactive"
     if boss["Warrior Lives"] < 1:
          return "This warrior is dead"
     if user["Warrior Lives"] < 1:
          return "You are dead. Cannot engage in battle"
     kill_feed = None
     item_strength = None
     battle_winner = None
     if read_battle_request["Item of choice"] == '1':
          item_strength = user["Sword Strength"]
          if user["Sword Strength"] > boss["Shield Strength"]:
               boss["Warrior Lives"] -= 1
               user["Sword Strength"] -= boss["Shield Strength"]
               boss["Shield Strength"] = 0
               user["Warrior Lives"] += 1
               kill_feed = f"{username} attacks {bossname} and {bossname} gets rinsed"
               battle_winner = 1
          elif user["Sword Strength"] < boss["Shield Strength"]:
                boss["Warrior Lives"] += 1
                boss["Shield Strength"] -= user["Sword Strength"]
                user["Sword Strength"] = 0
                user["Warrior Lives"] -= 1
                kill_feed = f"{username} attacks {bossname} and {username} gets pwned"
                battle_winner = 2
          else:
               boss["Warrior Lives"] -= 1
               user["Sword Strength"] = 0
               boss["Shield Strength"] = 0
               user["Warrior Lives"] -= 1
               kill_feed = f"{username} attacks {bossname} and both lose a life"
               battle_winner = 3
            
     if read_battle_request["Item of choice"] == '2':
            item_strength = user["Slaying Potion"]
            if user["Slaying Potion"] > boss["Healing Potion"]:
               boss["Warrior Lives"] -= 1
               user["Slaying Potion"] -= boss["Healing Potion"]
               boss["Healing Potion"] = 0
               user["Warrior Lives"] += 1
               kill_feed = f"{username} attacks {bossname} and {bossname} gets rinsed"
               battle_winner = 1
            elif user["Slaying Potion"] < boss["Healing Potion"]:
                boss["Warrior Lives"] += 1
                boss["Healing Potion"] -= user["Slaying Potion"]
                user["Slaying Potion"] = 0
                user["Warrior Lives"] -= 1
                kill_feed = f"{username} attacks {bossname} and {username} gets pwned"
                battle_winner = 2
            else:
               boss["Warrior Lives"] -= 1
               user["Slaying Potion"] = 0
               boss["Healing Potion"] = 0
               user["Warrior Lives"] -= 1
               kill_feed = f"{username} attacks {bossname} and both lose a life"
               battle_winner = 3

    
     confirmed_fights.append({"Requester": username, 
                              "Boss": bossname, 
                              "Fighting-item": read_battle_request["Item of choice"], 
                              "Fighting item strength": item_strength,
                              "Winner": battle_winner})      
    
     print(kill_feed)
     return kill_feed
               



          



while True:
            #Receiving Username and Password input from user.
            request, clientAddress = serverSocket.recvfrom(4096)
            read_request = pickle.loads(request)

            #Login Loop
            if read_request["Action"] == "Login":
        
                #Verifying login information and sending back message to client
                logging_on = verify_warrior_login(read_request)
                serverSocket.sendto(logging_on.encode(), clientAddress)
    
                if logging_on != "Successfully logged in.\n":
                    continue
                
                #Creating a new warrior object
                created_warrior = create_warrior(logging_on)
                packed_warrior = pickle.dumps(created_warrior)
                serverSocket.sendto(packed_warrior, clientAddress)


                #Verifying amount of lives for a warrior
                live_count = check_lives(created_warrior)
                serverSocket.sendto(live_count.encode(), clientAddress)
        
                #Sending client their beginning warrior stats
                warrior_stats = PrettyTable(["Lives Left", "Sword Strength", "Shield Strength", "Healing Potion Strength",
                                        "Slaying Potion Strength"])
                warrior_stats.add_row([created_warrior.warrior_lives, "unassigned", "unassigned",
                                "unassigned", "unassigned"])
                client_warrior = warrior_stats
                serverSocket.sendto(str(client_warrior).encode(), clientAddress)
        
                #Receiving users avatar and uploading it to the server
                client_avatar, clientAddress = serverSocket.recvfrom(65507)
                read_client_avatar = client_avatar
                directory = '/Users/daniel/Documents/CSUSM/CS 436/Python_Networking_Project/Avatars'
                image_bytes = BytesIO(read_client_avatar)
                image_bytes.seek(0)
                image = Image.open(image_bytes)
                filename = read_request["Username"] + ".jpg"
                folder_path = os.path.join(directory, filename)
                image.save(folder_path, 'JPEG')

                #Receiving updated warrior stats from client
                client_user_data, clientAddress = serverSocket.recvfrom(2048)
                read_client_data = pickle.loads(client_user_data)
                #Putting the updated warrior stats into a dictionary and sending the dictionary of dictionaries to client
                user_info_table[read_request["Username"]] = (read_client_data)
                packed_user_info_table = dill.dumps(user_info_table)
                serverSocket.sendto(packed_user_info_table, clientAddress)
                
            #Battle Loop
            elif read_request["Action"] == "Battle":

                battle_result = battle(read_request)
                serverSocket.sendto(battle_result.encode(), clientAddress)

                packed_user_info_table = dill.dumps(user_info_table)
                serverSocket.sendto(packed_user_info_table, clientAddress)