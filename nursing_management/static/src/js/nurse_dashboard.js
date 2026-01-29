/** @odoo-module **/

import { Component, onWillStart, onMounted, onWillUnmount, useState } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";

export class NurseUserInfo extends Component {

setup() {
    this.state = useState({
        name: "",
        email: "",
        completed_modules: 0,
        total_modules: 0,
        progress: 0,
        showCertificates: false,
        completedCourses: [],
        learningPaths: [],
        events : [],
        shifts: null,
        lastCourse: null,
        ongoing_course: null,

        basicCourses: [],
        coursesContents: [],
        currentCourse: {
            title: "",
            author: "",
            course_id: null
        },

        courseDetails: {
            total_duration: "",
            module_author: "",
            who_should_take: "",
            accredited_by: ""
        },

        page: "dashboard",
        activeContent: null,
        activeDocumentUrl: null,
        activeDocumentName: null,

        learningObjectives: "",

        expandedLessons: {},

        // Quiz-related state
        quizData: null,
        quizStarted: false,
        quizQuestions: [],
        expandedQuestions: {},
        selectedAnswers: {},
        showResults: false,
        quizScore: 0,
        correctAnswers: 0,
        totalQuestions: 0,

        // Assessment state
        quizResults: [],
        performanceStats: {},
        showEndShiftPopup: false,

        showResumePopup: false,
        resumeCourses: [],

    });

    // Bind all methods to preserve 'this' context
    this.openCourseDetails = this.openCourseDetails.bind(this);
    this.openContent = this.openContent.bind(this);
    this.closeContentViewer = this.closeContentViewer.bind(this);
    this.backToModules = this.backToModules.bind(this);
    this.toggleLesson = this.toggleLesson.bind(this);


    this.triggerEndShiftPopup = this.triggerEndShiftPopup.bind(this);
    this.closeEndShiftPopup = this.closeEndShiftPopup.bind(this);
    this.closeResumePopup = this.closeResumePopup.bind(this);
    this.openResumeCourse = this.openResumeCourse.bind(this);

    // Quiz method bindings
    this.loadQuizData = this.loadQuizData.bind(this);
    this.startQuiz = this.startQuiz.bind(this);
    this.laterQuiz = this.laterQuiz.bind(this);
    this.toggleQuestion = this.toggleQuestion.bind(this);
    this.selectAnswer = this.selectAnswer.bind(this);
    this.submitQuiz = this.submitQuiz.bind(this);
    this.saveAndExit = this.saveAndExit.bind(this);
    this.closeQuiz = this.closeQuiz.bind(this);
    this.retakeQuiz = this.retakeQuiz.bind(this);
    this.backToLessons = this.backToLessons.bind(this);
    this.getOptionLabel = this.getOptionLabel.bind(this);

    onWillStart(async () => {
        const data = await rpc("/nurse/dashboard/data", {});
        console.log("progress bar", data.progress);
        this.state.name = data.name;
        this.state.email = data.email;
        this.state.completed_modules = data.completed_modules;
        this.state.total_modules = data.total_modules;
        this.state.progress = data.progress;
        this.state.shifts = data.shifts;
        this.state.lastCourse = data.last_course;
        this.state.ongoing_course = data.ongoing_course;
        this.state.learningPaths = data.learning_paths || [];
    });

    onMounted(() => {
        document.body.classList.add("nursing-dashboard-lock");
        document.addEventListener("click", this._blockBack, true);
        this.initCalendar();
    });

    onWillUnmount(() => {
        document.body.classList.remove("nursing-dashboard-lock");
        document.removeEventListener("click", this._blockBack, true);
    });
}
    _blockBack = (ev) => {
        const breadcrumb = ev.target.closest(".breadcrumb a");
        if (breadcrumb) {
            ev.preventDefault();
            ev.stopPropagation();
            ev.stopImmediatePropagation();
            return false;
        }
    }

    triggerEndShiftPopup() {
    this.state.showEndShiftPopup = true;
}

closeEndShiftPopup() {
    this.state.showEndShiftPopup = false;
}


    initCalendar() {
        const calendarEl = document.getElementById("calendar");
        if (!calendarEl || !window.FullCalendar) return;

        const events = [];

        if (this.state.shifts) {
            events.push({
                title: "Nurse Shift",
                start: this.state.shifts.start_date,
                end: this.state.shifts.end_date,
            });
        }

this.state.learningPaths.forEach(course => {
    course.sections.forEach(section => {
        section.slides.forEach(slide => {
            if (slide.due_date) {
                events.push({
                    title: slide.slide_name,
                    start: slide.due_date,
                    allDay: true,
                    extendedProps: {
                        courseName: course.course_name,
                        sectionName: section.section_name,
                        status: slide.status,
                        slideId: slide.slide_id,
                        courseId: course.course_id,
                    }
                });
            }
        });
    });
});

        const calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: "dayGridMonth",
            height: "auto",
            headerToolbar: {
                left: "prev,next today",
                center: "title",
                right: "dayGridMonth,timeGridWeek,timeGridDay",
            },
            events: events,
        });

        calendar.render();
    }

    toggleSection(ev) {
        const section = ev.currentTarget.closest(".learning-section");
        const body = section.querySelector(".section-body");
        const icon = section.querySelector(".toggle-icon");

        const isCollapsed = section.classList.contains("collapsed");

        if (isCollapsed) {
            section.classList.remove("collapsed");
            body.style.display = "block";
            icon.classList.replace("fa-chevron-down", "fa-chevron-up");
        } else {
            section.classList.add("collapsed");
            body.style.display = "none";
            icon.classList.replace("fa-chevron-up", "fa-chevron-down");
        }
    }


    // ========================= ASSIGNED MODULES =========================
    async openAssignedModules() {
        const response = await rpc("/elearning/course/basic", {});
        console.log("courses", response);

        if (response.status && response.courses) {
            this.state.basicCourses = response.courses.map(course => ({
                course_id: course.course_id,
                course_title: course.course_title,
                module_author: course.module_author,
                image_url: course.image_url
            }));

            this.state.page = "modules";
            console.log("Loaded courses:", this.state.basicCourses);
        } else {
            this.state.basicCourses = [];
        }
    }

    // ========================= COURSE DETAILS =========================

    toggleLesson(contentId) {
    this.state.expandedLessons[contentId] = !this.state.expandedLessons[contentId];
}
async openCourseDetails(courseId, course) {
    try {
        if(course === "lessons") {
            // Fetch course contents
            const res = await rpc("/elearning/course/with_contents", { courseId });
            console.log("Course contents response:", res);

            if (!res || !res.status || !res.data) {
                console.error("Invalid response format:", res);
                return;
            }

            const courseData = res.data;

            // Set current course info
            this.state.currentCourse = {
                title: courseData.course_name || "Course",
                author: courseData.module_author || "Unknown",
                course_id: courseData.course_id || courseId
            };

            // Fetch course details (duration, author, who should take, etc.)
            await this.fetchCourseDetails(courseId);

            // Fetch learning objectives
            await this.fetchLearningObjectives(courseId);

            // Process contents
            const contentsArray = courseData.contents || [];

            if (Array.isArray(contentsArray)) {
                this.state.coursesContents = contentsArray.map(item => {
                    let cleanDocUrl = null;
                    if (item.document_url && item.document_url !== false) {
                        cleanDocUrl = item.document_url.replace("?download=true", "");
                    }

                    let embedVideoUrl = null;
                    if (item.video_url && item.video_url !== false) {
                        const videoUrl = item.video_url;
                        if (videoUrl.includes('youtube.com') || videoUrl.includes('youtu.be')) {
                            let videoId = '';
                            if (videoUrl.includes('shorts/')) {
                                videoId = videoUrl.split('shorts/')[1].split('?')[0];
                            } else if (videoUrl.includes('watch?v=')) {
                                videoId = videoUrl.split('watch?v=')[1].split('&')[0];
                            } else if (videoUrl.includes('youtu.be/')) {
                                videoId = videoUrl.split('youtu.be/')[1].split('?')[0];
                            }
                            if (videoId) {
                                embedVideoUrl = `https://www.youtube.com/embed/${videoId}`;
                            }
                        } else {
                            embedVideoUrl = videoUrl;
                        }
                    }

                    return {
                        content_id: item.content_id,
                        title: item.title,
                        type: item.type,
                        duration: typeof item.duration === 'string' ? item.duration : Math.round(item.duration),
                        video_url: embedVideoUrl,
                        document_url: cleanDocUrl,
                        document_name: item.document_name,
                        completed: item.completed || false,
                        languages: item.languages || null,
                        key_points: item.key_points || null
                    };
                });

                // Initialize all lessons as collapsed
                this.state.expandedLessons = {};
                this.state.coursesContents.forEach(content => {
                    this.state.expandedLessons[content.content_id] = false;
                });

                console.log("Processed contents:", this.state.coursesContents);
            } else {
                console.warn("No contents found in response");
                this.state.coursesContents = [];
            }

            this.state.page = "lessons";

        } else if(course === "practice") {
            // Fetch learning objectives
            await this.fetchLearningObjectives(courseId);

            // Fetch quiz data
            await this.loadQuizData(courseId);
            this.state.page = "practice";
        }
        else if(course === "sops") {
            console.log("SOPs section - to be implemented");
        }
    } catch (error) {
        console.error("Error loading course details:", error);
        this.state.coursesContents = [];
    }
}

// Add this new method to fetch course details:
async fetchCourseDetails(courseId) {
    try {
        console.log(`Fetching course details for course id ${courseId}`);
        const response = await rpc("/api/course/details", {
            course_id: courseId
        });

        console.log("Course details response:", response);

        if (response && response.status && response.data) {
            this.state.courseDetails = {
                total_duration: response.data.total_duration || "3-4 hours",
                module_author: response.data.module_author || "Unknown",
                who_should_take: response.data.who_should_take || "All nurses",
                accredited_by: response.data.accredited_by || ""
            };
            console.log("Loaded course details:", this.state.courseDetails);
        } else {
            console.warn("No course details found:", response.message);
            this.state.courseDetails = {
                total_duration: "3-4 hours",
                module_author: "Unknown",
                who_should_take: "All nurses",
                accredited_by: ""
            };
        }
    } catch (error) {
        console.error("Error loading course details:", error);
        this.state.courseDetails = {
            total_duration: "3-4 hours",
            module_author: "Unknown",
            who_should_take: "All nurses",
            accredited_by: ""
        };
    }
}

    // ========================= LEARNING OBJECTIVES =========================
    async fetchLearningObjectives(courseId) {
    try {
        console.log(`course id ${courseId}`)
        const response = await rpc("/api/course/learning_objectives", {
            course_id: courseId
        });

        console.log("Learning objectives response:", response);

        if (response && response.status) {
            this.state.learningObjectives = response.learning_objectives || "";
            console.log("Loaded learning objectives:", this.state.learningObjectives);
        } else {
            console.warn("No learning objectives found:", response.message);
            this.state.learningObjectives = "";
        }
    } catch (error) {
        console.error("Error loading learning objectives:", error);
        this.state.learningObjectives = "";
    }
}


    // ========================= CONTENT VIEWER =========================
// Open content viewer:
openContent(content) {
    console.log("Opening content:", content);
    this.state.activeContent = { ...content };

    if (content.type === 'document' && content.document_url) {
        this.state.activeDocumentUrl = content.document_url;
        this.state.activeDocumentName = content.document_name || content.title;
    }
}

   // Close content viewer:
closeContentViewer() {
    this.state.activeContent = null;
    this.state.activeDocumentUrl = null;
    this.state.activeDocumentName = null;
}

backToModules() {
    this.state.page = "modules";
    this.state.coursesContents = [];
    this.state.currentCourse = {
        title: "",
        author: "",
        course_id: null
    };
    this.state.expandedLessons = {};
}

    async sampleData(){
        const last_quiz = await rpc("/last_quiz_results", {});
        console.log("last_quiz",last_quiz)
        last_quiz.results.map(content=>{
        console.log("Content",content)
        })
    }

    // ========================= OTHER ACTIONS =========================
async resumeCourse() {
    const response = await rpc("/nurse/resume/courses", {});
    console.log("response Resume where I left off", response);

    if (response.status) {
        this.state.resumeCourses = response.resume_courses;
        this.state.showResumePopup = true;
    }
}

closeResumePopup() {
    this.state.showResumePopup = false;
}

openResumeCourse(course) {
    console.log("Resume clicked:", course);
}



    async downloadCertificates() {
        const result = await rpc("/nurse/completed_courses", {});
        this.state.completedCourses = result;
        this.state.showCertificates = true;
    }

    openLastQuizResult() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Quiz Result',
            res_model: 'last.quiz.result',
            views: [[false, 'list'], [false, 'form']],
            target: 'current',
        });
    }

    openDiscuss() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Message',
            res_model: 'mail.channel',
            views: [[false, 'kanban'], [false, 'form']],
            target: 'current',
            context: { search_default_my_channels: 1 },
        });
    }

    openForum() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Forum',
            res_model: 'discuss.channel',
            views: [[false, 'kanban']],
            target: 'current',
        });
    }

    openTickets() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Help Desk',
            res_model: 'helpdesk.ticket',
            views: [[false, 'kanban']],
            target: 'current',
        });
    }

    openCalendar() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Schedule',
            res_model: 'calendar.event',
            views: [[false, 'calendar'], [false, 'list'], [false, 'form']],
            target: 'current',
        });
    }
// ========================= ASSESSMENTS & FEEDBACK =========================
    async openAssessments() {
        try {
            const response = await rpc("/last_quiz_results", {});
            console.log("Quiz results response:", response);

            if (response && response.results) {
                this.state.quizResults = response.results;

                // Calculate performance stats
                const totalQuizzes = response.results.length;
                const passedQuizzes = response.results.filter(q => q.score_percentage >= 80).length;

                this.state.performanceStats = {
                    quizzesPassed: totalQuizzes > 0 ? Math.round((passedQuizzes / totalQuizzes) * 100) : 0,
                    simulationSuccessRate: 94, // Mock data - replace with real calculation
                    timeSpentLearning: "18h", // Mock data
                    supervisorEntries: 3, // Mock data
                    retakes: response.results.filter(q => q.quiz_attempt > 1).length
                };

                this.state.page = "assessments";
                console.log("Loaded quiz results:", this.state.quizResults);
            } else {
                this.state.quizResults = [];
                this.state.page = "assessments";
            }
        } catch (error) {
            console.error("Error loading quiz results:", error);
            this.state.quizResults = [];
            this.state.page = "assessments";
        }
    }

    backToDashboardFromAssessments() {
        this.state.page = "dashboard";
        this.state.quizResults = [];
    }



    // ========================= PRACTICE QUIZ METHODS =========================

getOptionLabel(index) {
    return String.fromCharCode(65 + index);
}

async loadQuizData(courseId) {
    try {
        // First, get the course details to find the quiz slide
        const courseRes = await rpc("/elearning/course/with_contents", { courseId });

        if (!courseRes || !courseRes.status || !courseRes.data) {
            console.error("Failed to load course data");
            this.state.quizData = null;
            return;
        }

        const courseData = courseRes.data;
        this.state.currentCourse = {
            title: courseData.course_name || "Course",
            author: courseData.module_author || "Unknown",
            course_id: courseData.course_id || courseId
        };

        // Find quiz slides from contents
        const quizSlide = courseData.contents?.find(content => content.type === 'quiz');

        if (!quizSlide) {
            console.warn("No quiz found for this course");
            this.state.quizData = null;
            return;
        }

        // Fetch quiz questions
        const quizRes = await rpc("/api/course/quiz/questions", {
            course_id: courseId,
            slide_id: quizSlide.content_id
        });

        console.log("Quiz questions response:", quizRes);

        if (quizRes && quizRes.status && quizRes.quiz) {
            const quiz = quizRes.quiz;

            // Count question types
            const mcqCount = quiz.questions.filter(q =>
                q.options && q.options.length > 0
            ).length;

            this.state.quizData = {
                slide_id: quiz.slide_id,
                title: quiz.title,
                total_questions: quiz.total_questions,
                mcq_count: mcqCount,
                drag_drop_count: 0, // Mock - update based on your data
                multiple_choice_count: quiz.total_questions - mcqCount,
                image_url: null, // Add if you have quiz images
                questions: quiz.questions
            };

            console.log("Loaded quiz data:", this.state.quizData);
        } else {
            this.state.quizData = null;
        }
    } catch (error) {
        console.error("Error loading quiz data:", error);
        this.state.quizData = null;
    }
}

startQuiz() {
    if (!this.state.quizData || !this.state.quizData.questions) {
        console.error("No quiz questions available");
        return;
    }

    this.state.quizStarted = true;
    this.state.quizQuestions = this.state.quizData.questions;
    this.state.expandedQuestions = {};
    this.state.selectedAnswers = {};
    this.state.showResults = false;

    // Initialize all questions as collapsed
    this.state.quizQuestions.forEach(q => {
        this.state.expandedQuestions[q.question_id] = false;
    });

    console.log("Quiz started with", this.state.quizQuestions.length, "questions");
}

laterQuiz() {
    // Return to lessons page
    this.state.page = "lessons";
    this.state.quizStarted = false;
}

toggleQuestion(questionId) {
    this.state.expandedQuestions[questionId] = !this.state.expandedQuestions[questionId];
}

selectAnswer(questionId, optionId) {
    if (this.state.showResults) {
        // Don't allow changing answers after submission
        return;
    }
    this.state.selectedAnswers[questionId] = optionId;
    console.log("Selected answer:", questionId, optionId);
}

async submitQuiz() {
    if (!this.state.quizQuestions || this.state.quizQuestions.length === 0) {
        console.error("No questions to submit");
        return;
    }

    // Check if all questions are answered
    const unanswered = this.state.quizQuestions.filter(
        q => !this.state.selectedAnswers[q.question_id]
    );

    if (unanswered.length > 0) {
        alert(`Please answer all questions. ${unanswered.length} question(s) remaining.`);
        return;
    }

    // Calculate score
    let correct = 0;
    this.state.quizQuestions.forEach(question => {
        const selectedOptionId = this.state.selectedAnswers[question.question_id];
        const selectedOption = question.options.find(opt => opt.option_id === selectedOptionId);

        if (selectedOption && selectedOption.is_correct) {
            correct++;
        }
    });

    const total = this.state.quizQuestions.length;
    const score = Math.round((correct / total) * 100);

    this.state.correctAnswers = correct;
    this.state.totalQuestions = total;
    this.state.quizScore = score;
    this.state.showResults = true;

    // Expand all questions to show results
    this.state.quizQuestions.forEach(q => {
        this.state.expandedQuestions[q.question_id] = true;
    });

    console.log(`Quiz submitted: ${correct}/${total} correct (${score}%)`);

    // Optional: Send results to backend
    try {
        await rpc("/api/course/quiz/submit", {
            course_id: this.state.currentCourse.course_id,
            slide_id: this.state.quizData.slide_id,
            answers: this.state.selectedAnswers,
            score: score
        });
    } catch (error) {
        console.error("Error submitting quiz results:", error);
    }
}

saveAndExit() {
    // Save progress and return to lessons
    console.log("Saving quiz progress...");

    // Optional: Save to backend
    try {
        rpc("/api/course/quiz/save_progress", {
            course_id: this.state.currentCourse.course_id,
            slide_id: this.state.quizData.slide_id,
            answers: this.state.selectedAnswers
        });
    } catch (error) {
        console.error("Error saving quiz progress:", error);
    }

    this.state.page = "lessons";
    this.state.quizStarted = false;
}

closeQuiz() {
    this.state.page = "lessons";
    this.state.quizStarted = false;
    this.state.showResults = false;
    this.state.selectedAnswers = {};
}

retakeQuiz() {
    this.state.showResults = false;
    this.state.selectedAnswers = {};
    this.state.quizScore = 0;
    this.state.correctAnswers = 0;

    // Collapse all questions
    this.state.quizQuestions.forEach(q => {
        this.state.expandedQuestions[q.question_id] = false;
    });

    console.log("Retaking quiz...");
}

backToLessons() {
    this.state.page = "lessons";
    this.state.quizStarted = false;
    this.state.quizData = null;
}

}

NurseUserInfo.template = "NurseUserInfo";
registry.category("actions").add("nurse_user_info", NurseUserInfo);