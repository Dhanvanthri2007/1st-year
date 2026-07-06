#include <iostream>
using namespace std;

//  Base Class
class Transaction {
protected:
    int id;
    float amount;
    string type;   // to identify object
    string extra;  // category/source

public:
    Transaction() {					//constructor overloading
        id = 0;
        amount = 0;
        type = "";
        extra = "";
    }

    Transaction(int i, float a, string t, string e) {			//Constructor overloading(compile time overloading)
        id = i;
        amount = a;
        type = t;
        extra = e;
    }

    virtual void display() {
        cout << type << " -> ID: " << id
             << " Amount: " << amount
             << " " << extra << endl;
    }

    string getType() { 
	return type; 
	}
    
	int getId() { 
	return id; 
	}
    
	float getAmount() { 
	return amount; 
	}
    
	string getExtra() { 
	return extra; 
	}
};

//  Expense Class
class Expense : public Transaction {
public:
    Expense(int i, float a, string c)
        : Transaction(i, a, "Expense", c) {}
};

//  Income Class
class Income : public Transaction {
public:
    Income(int i, float a, string s)
        : Transaction(i, a, "Income", s) {}
};


Transaction records[500];		//array of objects
int countRecords = 0;

// Save to file
void saveToFile() {
    FILE *fp = fopen("data1.txt", "w");

    if (fp == NULL) {
        cout << "File error!\n";
        return;
    }

    for (int i = 0; i < countRecords; i++) {
        fprintf(fp, "%s %d %.2f %s\n",
                records[i].getType().c_str(),
                records[i].getId(),
                records[i].getAmount(),
                records[i].getExtra().c_str());
    }

    fclose(fp);
}

//  Load from file
void loadFromFile() {
    FILE *fp = fopen("data1.txt", "r");

    if (fp == NULL) return;

    char type[20], extra[50];
    int id;
    float amount;

    while (fscanf(fp, "%s %d %f %s", type, &id, &amount, extra) != EOF) {
        if (string(type) == "Expense")
            records[countRecords++] = Expense(id, amount, extra);
        else
            records[countRecords++] = Income(id, amount, extra);
    }

    fclose(fp);
}

//  Add Expense
void addExpense() {
	float TotalExpense=0;
    if (countRecords >= 500) {
        cout << "Storage full!\n";
        return;
    }

    int id;
    float amount;
    string category;
    cout << "Enter ID: ";
        cin >> id;

	while(true){
	
    try {
        
        cout << "Enter Amount: ";
        cin >> amount;

        if (cin.fail()|| amount<0){
        	cin.clear();				//reset fail state
        	cin.ignore(1000,'\n');		//remove invalid input
        	throw "Invalid Amount!";
		}
		break;

        

    } catch (const char* msg) {
        cout << "Error: " << msg << endl;
    }
}
cout << "Enter Category: ";
        cin >> category;

        records[countRecords++] = Expense(id, amount, category);
        cout << "Expense added!\n";
        saveToFile(); cout << "Saved!\n";
    
}

// ?? Add Income
void addIncome() {
    if (countRecords >= 500) {
        cout << "Storage full!\n";
        return;
    }

    int id;
    float amount;
    string source;
	
	cout << "Enter ID: ";
    cin >> id;
    while(true){
    try {
        

        cout << "Enter Amount: ";
        cin >> amount;

        if (cin.fail()|| amount<0){
        	cin.clear();		//reset fail state
        	cin.ignore(1000,'\n');		//remove invalid input
        	throw "Invalid Amount!";
		}
      break;      

        
    } catch (const char* msg) {
        cout << "Error: " << msg << endl;
    }
	}
    cout << "Enter Source: ";
    cin >> source;

    records[countRecords++] = Income(id, amount, source);
    cout << "Income added!\n";
    saveToFile(); cout << "Saved!\n";

}

// Display all
void displayAll() {
    if (countRecords == 0) {
        cout << "No records found!\n";
        return;
    }

    for (int i = 0; i < countRecords; i++) {
        records[i].display();
    }
}

//  Search
void searchTransaction() {
    int id;
    cout << "Enter ID to search: ";
    cin >> id;

    bool found = false;

    for (int i = 0; i < countRecords; i++) {
        if (records[i].getId() == id) {
            records[i].display();
            found = true;
        }
    }

    if (!found)
        cout << "Transaction not found!\n";
}

//  Balance
void calculateBalance() {
    float balance = 0;

    for (int i = 0; i < countRecords; i++) {
        if (records[i].getType() == "Income")
            balance += records[i].getAmount();
        else
            balance -= records[i].getAmount();
    }

    cout << "Current Balance: " << balance << endl;
}

// Main
int main() {
    loadFromFile();

    int choice;

    do {
        cout << "\n===== Expense Tracker =====\n";
        cout << "1. Add Expense\n";
        cout << "2. Add Income\n";
        cout << "3. View All\n";
        cout << "4. Search by ID\n";
        cout << "5. Show Balance\n";
        cout << "6. Exit\n";
        cout << "Enter choice: ";
        cin >> choice;

        switch (choice) {
            case 1: addExpense(); break;
            case 2: addIncome(); break;
            case 3: displayAll(); break;
            case 4: searchTransaction(); break;
            case 5: calculateBalance(); break;
            case 6: saveToFile(); cout << "Saved!\n"; break;
            default: cout << "Invalid choice!\n";
        }

    } while (choice != 6);

    return 0;
}


