#include <iostream>
#include <iomanip>
#include <string>
#include <limits>
using namespace std;

const int MAX_PATIENTS = 100;
const int TABLE_SIZE = 101;

struct Patient {
    int id;
    string name;
    int age;
    string problem;
    int urgency;
    int order;
    bool active;
};

// LINKED LIST: keeps the arrival and service history.
struct HistoryNode {
    string detail;
    HistoryNode* next;
    HistoryNode(const string& value) : detail(value), next(nullptr) {}
};

class HistoryList {
private:
    HistoryNode* head = nullptr;
public:
    ~HistoryList() {
        while (head) {
            HistoryNode* temp = head;
            head = head->next;
            delete temp;
        }
    }
    void add(const string& detail) {
        HistoryNode* node = new HistoryNode(detail);
        node->next = head;
        head = node;
    }
    void display() const {
        if (!head) {
            cout << "No history recorded yet.\n";
            return;
        }
        cout << "\n--- Latest activity first ---\n";
        for (HistoryNode* p = head; p; p = p->next)
            cout << "- " << p->detail << '\n';
    }
};

// HASH TABLE (separate chaining): finds a patient using patient ID.
class PatientHashTable {
private:
    struct Node {
        Patient data;
        Node* next;
        Node(const Patient& p) : data(p), next(nullptr) {}
    };
    Node* buckets[TABLE_SIZE]{};
public:
    ~PatientHashTable() {
        for (int i = 0; i < TABLE_SIZE; ++i) {
            while (buckets[i]) {
                Node* temp = buckets[i];
                buckets[i] = buckets[i]->next;
                delete temp;
            }
        }
    }
    void insert(const Patient& patient) {
        int index = patient.id % TABLE_SIZE;
        Node* node = new Node(patient);
        node->next = buckets[index];
        buckets[index] = node;
    }
    Patient* search(int id) {
        int index = id % TABLE_SIZE;
        for (Node* p = buckets[index]; p; p = p->next)
            if (p->data.id == id) return &p->data;
        return nullptr;
    }
};

// ARRAY-BASED PRIORITY QUEUE: smaller urgency number means higher priority.
// Equal urgency patients remain in arrival order.
class EmergencyPriorityQueue {
private:
    Patient items[MAX_PATIENTS];
    int count = 0;
public:
    static string urgencyName(int urgency) {
        switch (urgency) {
            case 1: return "Critical";
            case 2: return "High";
            case 3: return "Medium";
            default: return "Low";
        }
    }
    bool enqueue(const Patient& patient) {
        if (count == MAX_PATIENTS) return false;
        int i = count;
        while (i > 0 && items[i - 1].urgency > patient.urgency) {
            items[i] = items[i - 1];
            --i;
        }
        items[i] = patient;
        ++count;
        return true;
    }
    bool dequeue(Patient& served) {
        if (count == 0) return false;
        served = items[0];
        for (int i = 1; i < count; ++i) items[i - 1] = items[i];
        --count;
        return true;
    }
    void display() const {
        if (count == 0) {
            cout << "Emergency queue is empty.\n";
            return;
        }
        for (int i = 0; i < count; ++i)
            cout << "ID: " << items[i].id << " | " << items[i].name
                 << " | " << urgencyName(items[i].urgency) << '\n';
    }
};

// CIRCULAR ARRAY QUEUE: normal OPD patients are served in arrival order.
class OPDQueue {
private:
    Patient items[MAX_PATIENTS];
    int front = 0, rear = 0, count = 0;
public:
    bool enqueue(const Patient& patient) {
        if (count == MAX_PATIENTS) return false;
        items[rear] = patient;
        rear = (rear + 1) % MAX_PATIENTS;
        ++count;
        return true;
    }
    bool dequeue(Patient& served) {
        if (count == 0) return false;
        served = items[front];
        front = (front + 1) % MAX_PATIENTS;
        --count;
        return true;
    }
    void display() const {
        if (count == 0) {
            cout << "OPD queue is empty.\n";
            return;
        }
        for (int i = 0; i < count; ++i) {
            const Patient& p = items[(front + i) % MAX_PATIENTS];
            cout << "ID: " << p.id << " | " << p.name << '\n';
        }
    }
};

int main() {
    EmergencyPriorityQueue emergencyQueue;
    OPDQueue opdQueue;
    PatientHashTable patientRecords;
    HistoryList history;

    int nextPatientId = 1001;
    int arrivalOrder = 0;
    int choice = -1;

    while (true) {
        cout << "\n========== HOSPITAL EMERGENCY MANAGER ==========\n"
             << "1. Register emergency patient\n"
             << "2. Register normal OPD patient\n"
             << "3. Serve most urgent emergency patient\n"
             << "4. Serve next OPD patient\n"
             << "5. Search patient by ID\n"
             << "6. Display waiting patients\n"
             << "7. Display arrival/service history\n"
             << "0. Exit\n"
             << "Enter choice: ";

        if (!(cin >> choice)) {
            cin.clear();
            cin.ignore(numeric_limits<streamsize>::max(), '\n');
            cout << "Invalid input. Please enter a number.\n";
            continue;
        }

        if (choice == 0) {
            cout << "Thank you. Hospital system closed.\n";
            break;
        }

        if (choice == 1 || choice == 2) {
            Patient p{};
            p.id = nextPatientId++;
            p.active = true;
            p.order = ++arrivalOrder;

            cout << "Patient name: ";
            cin >> ws;
            getline(cin, p.name);

            cout << "Patient age: ";
            while (!(cin >> p.age) || p.age < 0) {
                cin.clear();
                cin.ignore(numeric_limits<streamsize>::max(), '\n');
                cout << "Enter a valid age: ";
            }

            cout << "Problem/reason for visit: ";
            cin >> ws;
            getline(cin, p.problem);

            if (choice == 1) {
                cout << "Urgency (1=Critical, 2=High, 3=Medium, 4=Low): ";
                while (!(cin >> p.urgency) || p.urgency < 1 || p.urgency > 4) {
                    cin.clear();
                    cin.ignore(numeric_limits<streamsize>::max(), '\n');
                    cout << "Enter urgency from 1 to 4: ";
                }
                if (!emergencyQueue.enqueue(p)) {
                    cout << "Emergency queue is full; patient was not registered.\n";
                    --nextPatientId;
                    --arrivalOrder;
                    continue;
                }
            } else {
                p.urgency = 4;
                if (!opdQueue.enqueue(p)) {
                    cout << "OPD queue is full; patient was not registered.\n";
                    --nextPatientId;
                    --arrivalOrder;
                    continue;
                }
            }

            patientRecords.insert(p);
            history.add("Registered patient ID " + to_string(p.id) + " (" + p.name + ")");
            cout << "Patient registered successfully. Patient ID: " << p.id << '\n';
        }
        else if (choice == 3 || choice == 4) {
            Patient served{};
            bool success = (choice == 3)
                ? emergencyQueue.dequeue(served)
                : opdQueue.dequeue(served);

            if (!success) {
                cout << "There is no patient waiting in this queue.\n";
            } else {
                Patient* record = patientRecords.search(served.id);
                if (record) record->active = false;
                cout << "Now serving: " << served.name
                     << " | Patient ID: " << served.id << '\n';
                history.add("Served patient ID " + to_string(served.id) + " (" + served.name + ")");
            }
        }
        else if (choice == 5) {
            int id;
            cout << "Enter patient ID: ";
            if (!(cin >> id)) {
                cin.clear();
                cin.ignore(numeric_limits<streamsize>::max(), '\n');
                cout << "Invalid patient ID.\n";
                continue;
            }
            Patient* p = patientRecords.search(id);
            if (!p) {
                cout << "Patient not found.\n";
            } else {
                cout << "\nPatient Record\n"
                     << "ID: " << p->id << '\n'
                     << "Name: " << p->name << '\n'
                     << "Age: " << p->age << '\n'
                     << "Problem: " << p->problem << '\n'
                     << "Urgency: "
                     << (p->urgency == 4 ? "Normal OPD" :
                         EmergencyPriorityQueue::urgencyName(p->urgency)) << '\n'
                     << "Status: " << (p->active ? "Waiting" : "Served") << '\n';
            }
        }
        else if (choice == 6) {
            cout << "\n--- Emergency patients (priority order) ---\n";
            emergencyQueue.display();
            cout << "--- Normal OPD patients (arrival order) ---\n";
            opdQueue.display();
        }
        else if (choice == 7) {
            history.display();
        }
        else {
            cout << "Invalid menu choice. Please try again.\n";
        }
    }
    return 0;
}
