import random
import statistics as stats
import mysql.connector
from mysql.connector import Error

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'game_hub_db_corrected'

def initialize_database():
    try:
        conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            player_id INT AUTO_INCREMENT PRIMARY KEY,
            player_name VARCHAR(50) UNIQUE NOT NULL,
            current_score INT DEFAULT 0,
            high_score INT DEFAULT 0,
            games_played INT DEFAULT 0
        )
        """)
        cursor.execute("INSERT IGNORE INTO players (player_name) VALUES ('Player 1'), ('Player 2'), ('Player 3')")
        conn.commit()
        cursor.close()
        conn.close()
        print('>>> Database initialized successfully!')
        return True
    except Error as e:
        print(f"\n[INITIALIZATION ERROR]: {e}")
        print("Please check that your MySQL Server is running and your DB_PASSWORD is correct.")
        input("\nPress Enter to exit the program .....")
        return False

def get_db_connection():
    return mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME)

def fetch_players():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM players LIMIT 3")
    players = cursor.fetchall()
    cursor.close()
    conn.close()
    return players

def update_scores(player_id, points_earned): # Fixed argument name to match body
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT current_score, high_score, games_played FROM players WHERE player_id=%s", (player_id,))
    player = cursor.fetchone()
    if player:
        new_current = max(0, player['current_score'] + points_earned)
        new_games = player['games_played'] + 1
        new_high = max(player['high_score'], new_current)

        cursor.execute("""
        UPDATE players
        SET current_score=%s, high_score=%s, games_played=%s
        WHERE player_id=%s
        """, (new_current, new_high, new_games, player_id))
        conn.commit()
    cursor.close()
    conn.close()

def reset_current_scores():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE players SET current_score=0")
    conn.commit()
    cursor.close()
    conn.close()

# MINI GAMES

def rock_paper_scissors():
    print("\n--- Rock, Paper, Scissors ---")
    choices = ['rock', 'paper', 'scissors']
    user_choice = input('Enter Rock, Paper, Scissors: ').strip().lower()
    if user_choice not in choices:
        print('Invalid choice! Game canceled')
        return 0
    comp_choice = random.choice(choices)
    print(f"Computer chose: {comp_choice.capitalize()}")
    if user_choice == comp_choice:
        print("It's a tie (+1)")
        return 1
    elif (user_choice == 'rock' and comp_choice == 'scissors') or \
         (user_choice == 'paper' and comp_choice == 'rock') or \
         (user_choice == 'scissors' and comp_choice == 'paper'):
        print("You win (+5)")
        return 5
    else:
        print("You lose (-2)")
        return -2

def guess_the_number():
    print("\n--- Guess the Number ---")
    secret_number = random.randint(1, 20)
    print("I am thinking of a number between 1 and 20. You have 3 attempts.")
    for i in range(1, 4):
        try:
            guess = int(input(f"Attempt {i}: Enter your guess: "))
            if guess == secret_number:
                print("Spot on! (+10)")
                return 10
            elif guess > secret_number:
                print("Too high!")
            else:
                print("Too low!")
        except ValueError:
            print("Please enter a valid integer.")
    print(f"Game Over! The number was {secret_number}. (-3)")
    return -3

def jumbled_words():
    print("\n--- Jumbled Words ---")
    words = ['compiler', 'algorithm', 'terminal', 'inventory', 'biology', 'microprocessor', 'cybersecurity']
    secret_word = random.choice(words)
    word_list = list(secret_word)
    random.shuffle(word_list)
    jumbled = "".join(word_list)
    print(f"Unscramble this word: {jumbled}")
    guess = input("Your answer: ").strip().lower()
    if guess == secret_word:
        print("Correct! (+8)")
        return 8
    else:
        print(f"Wrong! The correct word was '{secret_word}'. (-2)")
        return -2

def lucky_7():
    print("\n--- Lucky 7 ---")
    print("Two dice will be rolled together. Guess if the sum is below 7, equal to 7 or above 7.")
    choice = input("Enter choice ('below', '7', 'above'): ").strip().lower()
    if choice not in ['below', '7', 'above']:
        print("Invalid Choice!")
        return 0
    d1, d2 = random.randint(1, 6), random.randint(1, 6)
    dice_sum = d1 + d2
    print(f"Dice rolled: {d1} + {d2} = {dice_sum}")
    if dice_sum < 7:
        actual = 'below'
    elif dice_sum == 7:
        actual = '7'
    else:
        actual = 'above'

    if choice == actual:
        reward = 15
        print(f"Correct! (+{reward})")
        return reward
    else:
        print("Incorrect guess! (-4)")
        return -4

def show_leaderboard():
    players = fetch_players() # Fixed variable name from 'player' to 'players'
    if not players:
        return

    print("\n" + "="*80)
    print("                              LEADERBOARD                               ")
    print("="*80)
    print(f"{'Player Name':<15}|{'Current Score':<15}|{'High Score':<12}|{'Games Played':<12}")
    print('-'*60)
    high_scores = []
    for p in players:
        print(f"{p['player_name']:<15}|{p['current_score']:<15}|{p['high_score']:<12}|{p['games_played']:<12}")
        high_scores.append(p['high_score'])
    print("="*80)
    if high_scores:
        print(f"Hub Analytics -> Average high score = {stats.mean(high_scores):.2f} | Peak high score: {max(high_scores)}")
        print("="*80)

def main():
    if not initialize_database():
        return
    print("\n" + "="*80)
    print("                    Welcome to Python Mini Game Hub                     ")
    print("="*80)
    reset_current_scores()

    while True:
        players = fetch_players()
        if len(players) < 3:
            print("Database setup error.")
            break
        print("\nSelect a Player profile to access:")
        for idx, p in enumerate(players, 1):
            print(f"{idx}. {p['player_name']} (Current Session Score: {p['current_score']})")
        print("4. View Metrics & Leaderboard Global Standings")
        print("5. Exit Hub")

        choice = input("Enter Choice (1-5): ").strip()
        if choice in ['1', '2', '3']:
            selected_player = players[int(choice) - 1]

            while True:
                print(f"\n---> Active Session: {selected_player['player_name']} (Score: {selected_player['current_score']})")
                print("Choose an Activity:")
                print("1. Play Rock Paper Scissors")
                print("2. Play Guess the number")
                print("3. Play Jumbled Words")
                print("4. Play Lucky 7")
                print("5. Exit Session (Return to main Menu)")

                game_choice = input("Enter Action (1-5): ").strip()
                if game_choice == '5':
                    print(f"Logging out of {selected_player['player_name']} session...")
                    break

                points = 0
                if game_choice == '1':
                    points = rock_paper_scissors()
                elif game_choice == '2':
                    points = guess_the_number()
                elif game_choice == '3':
                    points = jumbled_words()
                elif game_choice == '4':
                    points = lucky_7()
                else:
                    print("Invalid choice.")
                    continue

                # Update the database and the tracking variable
                update_scores(selected_player['player_id'], points)
                selected_player['current_score'] = max(0, selected_player['current_score'] + points)

        elif choice == '4':
            show_leaderboard()
        elif choice == '5':
            print("Thank you for playing!")
            break
        else:
            print("Invalid global choice. Please try again.")

if __name__ == '__main__':
    main()
