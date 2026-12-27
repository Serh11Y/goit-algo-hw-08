import pickle
from collections import UserDict
from datetime import date, datetime, timedelta


def save_data(book, filename="addressbook.pkl"):       # взяв із ДЗ без змін
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):             # взяв із рекомендованих матеріалів у ДЗ без змін
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()
    
def find_next_weekday(start_date, weekday):                                        
        days_ahead = weekday - start_date.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return start_date + timedelta(days=days_ahead)

def date_to_string(date):                                                          
        return date.strftime("%d.%m.%Y")

class Field: 
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field): 
    pass

class Phone(Field):
    def __init__(self, value):
        if not (isinstance(value, str) and value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value) 

class Birthday(Field):
    def __init__(self, value):
        formats = ("%Y-%m-%d", "%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y")
        parsed_date = None

        for fmt in formats:
            try:
                parsed_date = datetime.strptime(value, fmt)
                break
            except ValueError:
                continue

        if parsed_date is None:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

        super().__init__(parsed_date)

def input_error(func):                                                             
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as err:                                                  
            return str(err) or "Invalid input."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Not enough arguments."
    return inner
    
class Record: 
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        to_remove_phone = self.find_phone(phone)
        if to_remove_phone is None:
            raise ValueError(f"Phone {phone} not found.")
        self.phones.remove(to_remove_phone)

    def edit_phone(self, old_phone, new_phone):
        to_edit_phone = self.find_phone(old_phone)
        if to_edit_phone is None:
            raise ValueError(f"Phone {old_phone} not found.")
        checked = Phone(new_phone)
        index = self.phones.index(to_edit_phone)
        self.phones[index] = checked

    def find_phone(self, phone):
        for item in self.phones:
            if item.value == phone:
                return item
        return None

    def add_birthday(self, birthday):
        if isinstance(birthday, Birthday):
            self.birthday = birthday
        else:
            self.birthday = Birthday(birthday)

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones)
        birthday = (date_to_string(self.birthday.value.date()) if self.birthday is not None else "not set")
        return f"Contact name: {self.name.value}, phones: {phones}, birthday: {birthday}"

class AddressBook(UserDict):                                                        
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)

    def get_upcoming_birthdays(self, days = 7):                                      
        upcoming_birthdays = []
        today = date.today()

        for record in self.data.values():                                           
            if record.birthday is None:                                             
                continue
            birth_date = record.birthday.value.date()                               
            try:
                birthday_this_year = birth_date.replace(year=today.year)
            except ValueError:                                                                    
                birthday_this_year = date(today.year, 3, 1)                         
            if birthday_this_year < today:                                          
                try:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                except ValueError:
                    birthday_this_year = date(today.year + 1, 3, 1)
            days_until = (birthday_this_year - today).days
            if 0 <= days_until <= days:                                             
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() >= 5:
                    congratulation_date = find_next_weekday(congratulation_date, 0)
                upcoming_birthdays.append({
                    "name": record.name.value,
                    "birthday": date_to_string(congratulation_date),})
        return upcoming_birthdays

    def __str__(self):
        return "\n".join(str(record) for record in self.data.values())

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday_str, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    record.add_birthday(birthday_str)
    return "Birthday added."

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    if record.birthday is None:
        return "Birthday not set."
    return record.birthday.value.strftime("%d.%m.%Y")

@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays."
    return "\n".join(f"{item['name']}: {item['birthday']}" for item in upcoming)
                                          
def parse_input(user_input):                     
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args
                                             
@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args                                            
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):                                          
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def phone_username(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    if not record.phones:
        return "No phones set."
    return "; ".join(p.value for p in record.phones)


def all_contacts(book: AddressBook):
    if not book.data:
        return "Address book is empty."
    return str(book)   

def main():                                                                           
    book = load_data()                                  # замінив логіку виклику класу АдрессБук на запропоновану у цьому модулі
    print("Welcome to the assistant bot!")              # функція load_data всеодно повертає АддрессБук через try\except якщо файлу нема
    while True:
        user_input = input("Enter a command: ")
        if not user_input.strip():
            continue
        command, *args = parse_input(user_input)
        if command in ["close", "exit"]:
            print("Good bye!")
            save_data(book)                             # як було сказано у завданні, перед виходом з програми поставив посилання на функцію збереження файлу
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(phone_username(args, book))
        elif command == "all":
            print(all_contacts(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))   
        elif command == "show-birthday":
            print(show_birthday(args, book)) 
        elif command == "birthdays":
            print(birthdays(args, book))   
        else:
            print('Invalid command. Only use valid commands. Thank you in advance!')
            print('to go out just type "exit" of "close"')   


if __name__ == "__main__":
    main()






