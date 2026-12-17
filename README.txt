HOSPITAL EMERGENCY MANAGER - PROJECT 03
Course: Data Structures and Algorithms (COSC-2201)

FILES
- main.cpp: complete C++ source code
- Build_Project.bat: compiles the program
- Run_Project.bat: runs the program after successful compilation
- Proposal.txt: one-page project proposal
- Report.txt: project report, data structures and complexity
- TEST_CASES.txt: sample test plan

REQUIREMENT
C++17 compiler (g++). In VS Code, open this folder.
If g++ is already available in your terminal:
  g++ -std=c++17 -Wall -Wextra main.cpp -o HospitalEmergencyManager.exe
  .\HospitalEmergencyManager.exe

EASIEST WINDOWS METHOD
1. Double-click Build_Project.bat.
2. Wait for BUILD SUCCESSFUL.
3. Double-click Run_Project.bat.

MENU
1 register emergency patient; 2 register normal OPD patient;
3 serve most urgent emergency patient; 4 serve next OPD patient;
5 search by patient ID; 6 display waiting patients;
7 show history; 0 exit.

Patient IDs begin at 1001. Urgency: 1 Critical, 2 High, 3 Medium, 4 Low.
