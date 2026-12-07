// навчається в
MATCH (a:Student)-[:studiesAt]->(b:University) RETURN a,b LIMIT 30;

// належить до групи
MATCH (a:Student)-[:belongsToGroup]->(b:AcademicGroup) RETURN a,b LIMIT 30;

// викладає
MATCH (a:Teacher)-[:teaches]->(b:Course) RETURN a,b LIMIT 30;

// вивчає
MATCH (a:Student)-[:enrolledIn]->(b:Course) RETURN a,b LIMIT 30;

// цікавиться
MATCH (a:Student)-[:interestedIn]->(b:Course) RETURN a,b LIMIT 30;

// формує компетентність
MATCH (a:Course)-[:hasCompetency]->(b:Competency) RETURN a,b LIMIT 30;

// розвиває навичку
MATCH (a:Course)-[:developsSkill]->(b:Skill) RETURN a,b LIMIT 30;

// потребує навички
MATCH (a:Course)-[:requiresSkill]->(b:Skill) RETURN a,b LIMIT 30;

// має передумову
MATCH (a:Course)-[:hasPrerequisite]->(b:Course) RETURN a,b LIMIT 30;

// працює на кафедрі
MATCH (a:Teacher)-[:belongsToDepartment]->(b:Department) RETURN a,b LIMIT 30;

// виконує проєкт
MATCH (a:Student)-[:completesProject]->(b:Project) RETURN a,b LIMIT 30;

// використовує ресурс
MATCH (a:Course)-[:usesResource]->(b:LearningResource) RETURN a,b LIMIT 30;

// містить дисципліну
MATCH (a:EducationalProgram)-[:includesCourse]->(b:Course) RETURN a,b LIMIT 30;

// стосується дисципліни
MATCH (a:Project)-[:relatedTo]->(b:Course) RETURN a,b LIMIT 30;

// навчається за програмою
MATCH (a:AcademicGroup)-[:followsProgram]->(b:EducationalProgram) RETURN a,b LIMIT 30;

// оцінює результати
MATCH (a:Assessment)-[:assesses]->(b:Course) RETURN a,b LIMIT 30;