# Student Organization System
Student Name	    Student ID	
[Samuel Davis]	    [2604060]	
[Amari Patterson]	[2606003]	
[Ethan Taylor]	    [2606381]	
[Jaleel Williams]	[2606009]	
[Dominic Walford]   [2606341] 

# Course: CNS1001 – Contemporary Programming

# Problem Definition
Some university students experience difficulties managing and keeping track of their academic responsibilities, particularly their class schedules, tests and assignment deadlines. With multiple courses and different deadlines to manage, students may forget important dates, struggle to stay organized or fail to keep track of their academic performance.
To address this problem, I intend to develop a Student Organization System using Python. The program will allow students to input and manage their class timetables so they can view their schedules and know when their next classes begin. It will also allow students to record upcoming tests and assignment deadlines, helping them stay updated on important academic dates. Students will be able to monitor the progress of their assignments by marking them as not started, in progress or completed.
Additionally, students will be able to record their assignment and test scores to monitor their grades. The program will calculate their scores and provide an overview of their academic performance. An academic dashboard will also display important information, such as upcoming classes, pending assignments, approaching tests and current grades. The system will highlight upcoming and overdue deadlines to help students manage their time more effectively.
The overall aim of the program is to provide students with a centralized system that makes managing their academic responsibilities easier, improves organization and helps them stay on track throughout the semester.
 
# Program Description
The Student Organization System is a menu-driven Python application that allows students to organize and manage their academic information.
Main Features
•	User login and account creation.
•	Timetable management.
•	Assignment management.
•	Test and examination management.
•	Grade tracking.
•	Academic dashboard.
•	Saving and loading student information.

# Program Flow
The program begins with a login system. After successfully logging in, the student is presented with a main menu. The student can select the feature they want to use. The program continues running until the student chooses to exit.

# Programming Concepts Used
Functions: User-defined functions are used to separate the program into smaller tasks, making the code easier to understand and maintain.
Loops: Loops are used to keep menus running and allow users to repeat actions.
Conditionals: If, elif, and else statements are used to make decisions based on user selections and input.
Data Structures: Lists and dictionaries are used to organize information such as assignments, courses, and examinations.
Input Validation: User inputs are checked to prevent invalid information from being accepted.
Exception Handling: Try and except statements are used to handle errors and prevent the program from crashing when invalid input is entered.
File Handling: The program uses files to save and retrieve information so that student data can be available when the program is opened again.

# How to Run the Program
1.	Install Python 3.15.2 or the latest version
2.	Install Visual Studio Code or another Python editor.
3.	Download or clone the project repository.
4.	Open the project folder.
5.	Run the main Python file.
6. First-Time Setup (Login) When you run the program for the first time: It will ask you to create a username and password
This information is saved in login.txt. On future runs, you will be asked to log in with the same credentials

# How to Use the Program After logging in, you will see the Main Menu:
7. If you select 1 or press one on your keyboard then press enter the timetable menu will pop up. Where you can
Add courses with day and start/end time
Edit course name or schedule
Delete courses
View daily or weekly timetable
Sort timetable by day and time

8. If you select 2 Assignment Manager Menu will pop up where you can
Add assignments (name, course, deadline, optional score)
Edit any part of an assignment
Update status: Not Started / In Progress / Completed
View all assignments and their current status (including Overdue)
Delete assignments

9. Seclect 3: Test / Examination Manager
Add Tests or Exams
Edit type, title, course, date/time, and scores
Mark as Completed or reopen them
View by status: Today, Upcoming, Missed, Completed
Delete records

10. Select 4:  Grade Tracker
Shows all assignment scores
Shows all test/exam scores with percentages
Calculates course averages and overall averages

11. Select 5: Academic DashboardDisplays a summary of:
Today’s classes
Current assignments and their status
Upcoming / current tests and exams
Overall grades

12. Select 6: The program stops running

*Important things to note*
# All data is saved automatically in: student_data.json - timetable + assignments 
# exams.json - tests and exams  

# You can type cancel at most prompts if you want to stop an action.
# The program works fully offline.

# Python Version: 3.15.2

# Required Libraries
# Libraries and Purpose
datetime- Handles assignment deadlines and dates.
json - Saves and loads student information.
Os - Handles file and operating-system operations.
Shutil- High-level file operations (copy, move, delete files/directories, create archives)
datetime - Handles dates and times
Decimal - Provides precise decimal arithmetic
*All these libraries are used from the Python Standard Library*

# Sample Inputs and Outputs
Example 1: Main Menu
Input:1
Expected output:
The timetable management section opens.

Example 2: Invalid Menu Selection
Input:
abc
Expected output:
An error message is displayed, and the user is asked to enter a valid option.
![alt text](image-1.png)

# Manual Testing and Validation
Test Case	                        Input	                          Expected Output	                     Actual Output	                    Result
Valid menu choice	                  1	                              Selected option opens	              [![alt text](image-2.png)t]	        [Pass]
Invalid menu input                   abc	                          Error message displayed	          [![alt text](image-3.png)]	        [Pass]
Out-of-range menu choice 	          99	                          Error message displayed	          [![alt text](image-4.png)]	        [Pass]
Empty input	                     Press Enter	                      User is asked to enter a value	  [![alt text](image-5.png)]	        [Pass]
Valid assignment entry	    Valid assignment details	              Assignment is saved	              [![alt text](image-6.png)]	        [Pass]

# Challenges and Lessons Learned
One challenge was organizing the different features of the system so that they could work together. This required separating the program into functions and ensuring that information was saved correctly.
Another challenge was handling invalid user input. Using validation and exception handling helped prevent errors and made the program more reliable.

# AI Assistance Disclosure and References
# AI Tool Used: ChatGPT.
# Type of Assistance: Asked questions about Python syntax, debugging, program organization, README documentation, and GitHub.
# Verification: Suggestions were reviewed, tested in Python, and checked against the project requirements. The submitted code and explanations were reviewed by the group.

# Declaration of Authorship
"We declare that this work is our own, that any AI assistance is fully disclosed in this README, and that each of us can explain every part of the submitted code."
Member 1: [S.Davis]
Member 2: [E.Taylor]
Member 3: [J.Willaism]
Member 4: [A.Patterson]
Member 5: [D.Walford]

# Member Contribution Report
# Member 1 – [Samuel Davis]
Features/Functions: Responsible for developing the main menu function as well as helping to develop the timetable function. 
Testing: Tested the program to identify errors and ensure the features worked correctly.
Documentation: Created the Readme and assisted with preparing the project presentation

# Member 2 – [Ethan Taylor]
Features/Functions: Responsible for developing the timetable function.
Testing: Tested the program and checked for errors.
Documentation: Contributed to the group presentation.

# Member 3 – [Amari Patterson]
Features/functions: Responsible for developing the test/examination manager
Testing: Tested the program to ensure it worked as expected.
Documentation: Assisted with the presentation

# Member 4 – [Jaleel Williams]
Features/Functions: Responsible for developing the grade tracker and academic dashboard.
Testing:Helped test the program and identify possible improvements.
Documentation: Contributed to the project presentation

# Member 5 – [Dominic Walford]
Features/Features: Responsible for developing the assignment manager.
Testing: Tested the completed program and checked its functionality.
Documentation: Assisted with the final documentation and review.

