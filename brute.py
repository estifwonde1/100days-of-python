import itertools
import string

def brute_force_password(target_password, max_length=4):
    # Define the character pool (lowercase letters and digits)
    chars = string.ascii_lowercase + string.digits
    attempts = 0

    for length in range(1, max_length + 1):
        # Generate every possible combination of the current length
        for guess_tuple in itertools.product(chars, repeat=length):
            attempts += 1
            guess = ''.join(guess_tuple)
            
            if guess == target_password:
                return guess, attempts

    return None, attempts

# Example usage (for educational testing only)
secret = "a9z"
found, total_tries = brute_force_password(secret, max_length=4)
print(f"Found '{found}' in {total_tries} attempts.")
