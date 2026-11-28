"""
Bilingual (English / Arabic) content for the new features:

  * short educational feedback after every level
  * UI strings for the join / pending / results / error pages
  * the deterministic "Career Reality Check" report

Everything is rule-based: the same answers always give the same text, and no
randomness is used anywhere. Texts are stored as (english, arabic) pairs.
"""

from scoring import CATEGORIES, CATEGORY_MAX

LANGS = ("ar", "en")


def pick(pair, lang):
    return pair[1] if lang == "ar" else pair[0]


# =============================================================== names / labels
CATEGORY_NAME = {
    "academic": ("Academic Development", "التطور الأكاديمي"),
    "practical": ("Practical Experience", "الخبرة العملية"),
    "skills": ("Skills Development", "تطوير المهارات"),
    "networking": ("Networking & Teamwork", "العلاقات والعمل الجماعي"),
}

LEVEL_NAME = {
    1: ("Choose Your Path", "اختار طريقك"),
    2: ("Manage Your Time", "نظّم وقتك"),
    3: ("Develop Your Skills", "طوّر مهاراتك"),
    4: ("Gain Experience", "اكتسب الخبرة"),
    5: ("Build Your Network", "ابنِ علاقاتك المهنية"),
    6: ("Face a Challenge", "واجه التحدي"),
    7: ("The Big Opportunity", "الفرصة الكبرى"),
}

AWARD_NAME = {
    "career_mvp": ("Career MVP", "أفضل مسار مهني (Career MVP)"),
    "project_builder": ("Project Builder", "باني المشاريع (Project Builder)"),
    "academic_achiever": ("Academic Achiever", "المتفوق الأكاديمي (Academic Achiever)"),
    "networking_star": ("Networking Star", "نجم التواصل (Networking Star)"),
}

STATUS_NAME = {
    "completed": ("Completed", "أكمل"),
    "incomplete": ("Incomplete", "لم يكمل"),
    "in_progress": ("In Progress", "قيد اللعب"),
    "lobby": ("In Lobby", "في غرفة الانتظار"),
    "pending": ("Pending", "بانتظار الموافقة"),
    "rejected": ("Rejected", "مرفوض"),
    "removed": ("Removed", "محذوف"),
}

# ================================================================== UI strings
UI = {
    # landing
    "landing_title": ("Build Your Career", "Build Your Career"),
    "landing_scan": ("Scan the QR code shown by the organizer to join the game.",
                     "امسح رمز QR الذي يعرضه المنظّم للانضمام إلى اللعبة."),
    "landing_continue": ("Continue my game", "متابعة لعبتي"),

    # join
    "join_title": ("Join the Game", "انضم للعبة"),
    "join_sub": ("Enter a nickname to start your career journey.",
                 "اكتب اسمك المستعار لتبدأ رحلتك المهنية."),
    "nickname": ("Nickname", "الاسم المستعار"),
    "nickname_ph": ("Enter your nickname", "اكتب اسمك"),
    "join_btn": ("Join Now", "انضم الآن"),
    "join_late_note": (
        "The game has already started. Your request will be sent to the organizer for approval.",
        "اللعبة بدأت بالفعل. سيُرسل طلبك إلى المنظّم للموافقة عليه."),
    "join_late_btn": ("Request to Join", "إرسال طلب الانضمام"),
    "err_nickname": ("Please enter a nickname (1 to 25 characters).",
                     "يرجى كتابة اسم مستعار (من 1 إلى 25 حرفاً)."),
    "err_closed": ("This game has ended and is no longer accepting players.",
                   "انتهت هذه اللعبة ولم تعد تقبل لاعبين جدداً."),
    "err_bad_link": ("This joining link is not valid. Please scan the QR code again.",
                     "رابط الانضمام غير صالح. يرجى مسح رمز QR مرة أخرى."),
    "err_session": ("Please try again.", "يرجى المحاولة مرة أخرى."),

    # pending
    "pending_title": ("Waiting for Approval", "بانتظار الموافقة"),
    "pending_msg": ("Your request was sent to the organizer.",
                    "تم إرسال طلبك إلى المنظّم."),
    "pending_hint": ("Keep this page open. You will enter the game automatically once approved.",
                     "أبقِ هذه الصفحة مفتوحة. ستدخل اللعبة تلقائياً بمجرد الموافقة."),
    "rejected_title": ("Request Not Approved", "لم تتم الموافقة على الطلب"),
    "rejected_msg": ("The organizer did not approve your request to join this game.",
                     "لم يوافق المنظّم على طلب انضمامك إلى هذه اللعبة."),
    "removed_title": ("Removed from the Game", "تمت إزالتك من اللعبة"),
    "removed_msg": ("The organizer removed this player from the game.",
                    "قام المنظّم بإزالة هذا اللاعب من اللعبة."),
    "closed_title": ("Game Ended", "انتهت اللعبة"),
    "closed_msg": ("The game ended before your request was approved.",
                   "انتهت اللعبة قبل الموافقة على طلبك."),

    # feedback
    "fb_title": ("What you can learn from this", "ماذا نتعلم من هذا الاختيار"),
    "fb_saved": ("Your answer was saved.", "تم حفظ إجابتك."),
    "fb_points": ("Points earned in this level", "النقاط التي حصلت عليها في هذه المرحلة"),
    "fb_continue": ("Continue", "متابعة"),
    "fb_finish": ("See My Results", "عرض نتائجي"),
    "pts": ("pts", "نقطة"),

    # results
    "res_done_title": ("Congratulations! Career Journey Completed",
                       "مبروك! أكملت رحلتك المهنية"),
    "res_incomplete_title": ("The game has ended", "انتهت اللعبة"),
    "res_incomplete_msg": (
        "You did not finish all seven levels before the organizer ended the game. "
        "The points you earned are saved below.",
        "لم تُكمل المراحل السبع قبل أن ينهي المنظّم اللعبة. النقاط التي حصلت عليها محفوظة أدناه."),
    "res_status": ("Status", "الحالة"),
    "res_score": ("Your Final Score", "نتيجتك النهائية"),
    "res_levels": ("Levels completed", "المراحل المكتملة"),
    "res_awards": ("Awards", "الجوائز"),
    "res_awards_none": ("No award this time. Every journey is a chance to learn.",
                        "لا توجد جائزة هذه المرة. كل رحلة فرصة للتعلّم."),
    "res_awards_wait": ("Awards are announced when the organizer ends the game.",
                        "تُعلن الجوائز عندما ينهي المنظّم اللعبة."),
    "res_rank": ("Your rank", "ترتيبك"),
    "res_of": ("of", "من"),
    "res_wait_title": ("Game still running", "اللعبة ما زالت جارية"),
    "res_wait_msg": ("You finished! Final awards will appear when the organizer ends the game.",
                     "لقد أنهيت اللعبة! ستظهر الجوائز النهائية عندما ينهي المنظّم اللعبة."),
    "res_total_in": ("out of 100", "من 100"),
    "level": ("Level", "المرحلة"),
    "done": ("Done", "تم"),
    "not_done": ("Not completed", "لم تكتمل"),

    # career reality check
    "rc_title": ("Career Reality Check", "فحص الواقع المهني"),
    "rc_intro": ("A personal report based on your own choices in this game.",
                 "تقرير شخصي مبني على اختياراتك أنت في هذه اللعبة."),
    "rc_profile": ("Your Career Profile", "ملفك المهني"),
    "rc_strengths": ("Your Strengths", "نقاط قوتك"),
    "rc_improve": ("Areas to Improve", "جوانب تحتاج تطويراً"),
    "rc_steps": ("Your Next 3 Steps", "خطواتك الثلاث القادمة"),
    "rc_note": (
        "This report reflects only your choices in this game. It is a learning tool, "
        "not a prediction of your future career success.",
        "يعكس هذا التقرير اختياراتك في هذه اللعبة فقط. هو أداة للتعلّم وليس توقعاً لنجاحك المهني مستقبلاً."),

    # recovery
    "rec_title": ("Save your personal link", "احفظ رابطك الشخصي"),
    "rec_text": (
        "If you close the browser or switch phone, open this link to continue as the same player. "
        "Keep it private: anyone with the link can continue as you.",
        "إذا أغلقت المتصفح أو غيّرت هاتفك، افتح هذا الرابط لتكمل كنفس اللاعب. "
        "احتفظ به لنفسك: أي شخص يملك الرابط يمكنه المتابعة باسمك."),
    "rec_copy": ("Copy link", "نسخ الرابط"),
    "rec_copied": ("Copied!", "تم النسخ!"),

    # generic
    "err_title": ("Something went wrong", "حدث خطأ"),
    "back": ("Go back", "رجوع"),
    "home": ("Home", "الرئيسية"),
    "err_not_active": ("The game is not active right now.", "اللعبة غير نشطة حالياً."),
    "err_invalid_answer": ("Your answer is not valid. Please go back and check it.",
                           "إجابتك غير صالحة. يرجى الرجوع ومراجعتها."),
    "err_wrong_level": ("This level is not available for you now.",
                        "هذه المرحلة غير متاحة لك الآن."),
    "err_resume": ("This personal link is not valid.", "هذا الرابط الشخصي غير صالح."),
    "paused_title": ("Game Paused", "اللعبة متوقفة مؤقتاً"),
    "paused_msg": ("The organizer paused the game. Stay on this page; it will resume soon.",
                   "أوقف المنظّم اللعبة مؤقتاً. ابقَ في هذه الصفحة وستُستأنف قريباً."),
}


def ui(key, lang):
    return pick(UI[key], lang)


# ================================================== feedback after each level
FEEDBACK = {
    1: {
        "academic": (
            "A strong academic base opens doors, but employers also look for proof that you can apply what you learn. Pair your studies with projects, internships, or activities.",
            "الأساس الأكاديمي القوي يفتح الأبواب، لكن أصحاب العمل يبحثون أيضاً عن دليل على قدرتك على تطبيق ما تعلمته. ادعم دراستك بمشاريع وتدريب وأنشطة عملية."),
        "practical": (
            "Hands-on experience shows initiative and builds real skills. Remember that solid fundamentals from your studies make that experience more valuable.",
            "الخبرة العملية تُظهر المبادرة وتبني مهارات حقيقية. تذكّر أن الأساس الدراسي المتين يجعل هذه الخبرة أكثر قيمة."),
        "balanced": (
            "Combining study with practice is how most careers grow: studying gives you the concepts and practice shows you how to use them. The challenge is keeping both going at once.",
            "الجمع بين الدراسة والتطبيق هو ما تنمو به معظم المسارات المهنية: الدراسة تمنحك المفاهيم والممارسة تعلّمك كيف تستخدمها. التحدي هو الاستمرار في الاثنين معاً."),
    },
    2: {
        "top_academic": (
            "You invested most of your week in study. Strong fundamentals matter, but leave time for practice and for people too.",
            "خصصت معظم أسبوعك للدراسة. الأساس القوي مهم، لكن اترك وقتاً للتطبيق وللتواصل مع الناس أيضاً."),
        "top_practical": (
            "You invested most of your week in a practical project. Building something real is powerful; keep learning the theory behind it as well.",
            "خصصت معظم أسبوعك لمشروع عملي. بناء شيء حقيقي أمر قوي؛ واصل أيضاً تعلّم الأساس النظري وراءه."),
        "top_skills": (
            "You invested most of your week in learning a new skill. Continuous learning matters in every field; apply the skill to a real task so it sticks.",
            "خصصت معظم أسبوعك لتعلّم مهارة جديدة. التعلّم المستمر مهم في كل مجال؛ طبّق المهارة في مهمة حقيقية لترسخ."),
        "top_networking": (
            "You invested most of your week in professional events and networking. Relationships open doors, and they work best when backed by knowledge and real work.",
            "خصصت معظم أسبوعك للفعاليات المهنية وبناء العلاقات. العلاقات تفتح الأبواب، وتنجح أكثر عندما تدعمها المعرفة والعمل الحقيقي."),
        "balanced": (
            "Your week is spread across all four areas, which is how many professionals manage limited time. The trade-off is less depth in any single area.",
            "وزّعت أسبوعك على المجالات الأربعة، وهذا ما يفعله كثير من المحترفين مع الوقت المحدود. المقابل هو عمق أقل في كل مجال."),
        "zero_academic": (
            "You gave no time to academic study. Even one hour a week keeps your foundations growing.",
            "لم تخصص وقتاً للدراسة الأكاديمية. حتى ساعة واحدة أسبوعياً تُبقي أساسك في نمو."),
        "zero_practical": (
            "You gave no time to a practical project. Even one hour a week turns ideas into something you can show.",
            "لم تخصص وقتاً لمشروع عملي. حتى ساعة واحدة أسبوعياً تحوّل أفكارك إلى شيء يمكنك عرضه."),
        "zero_skills": (
            "You gave no time to learning a new skill. Even one hour a week adds up over a semester.",
            "لم تخصص وقتاً لتعلّم مهارة جديدة. حتى ساعة واحدة أسبوعياً تتراكم على مدار الفصل."),
        "zero_networking": (
            "You gave no time to networking. Even one hour a week can start professional relationships.",
            "لم تخصص وقتاً لبناء العلاقات. حتى ساعة واحدة أسبوعياً قد تبدأ علاقات مهنية."),
    },
    3: {
        "communication": (
            "Communication helps you explain ideas, work with others, and be understood in interviews and teams.",
            "التواصل يساعدك على شرح أفكارك والعمل مع الآخرين وأن تكون مفهوماً في المقابلات والفرق."),
        "programming": (
            "Programming lets you build and automate solutions, and it is in demand well beyond technology companies.",
            "البرمجة تتيح لك بناء الحلول وأتمتتها، والطلب عليها يتجاوز شركات التقنية بكثير."),
        "problem_solving": (
            "Problem solving is what employers hire for: breaking a vague issue into steps and finding a workable answer.",
            "حل المشكلات هو ما يبحث عنه أصحاب العمل: تقسيم مشكلة غامضة إلى خطوات وإيجاد حل قابل للتنفيذ."),
        "leadership": (
            "Leadership is guiding people toward a shared goal, and it grows through practice in small team roles.",
            "القيادة هي توجيه الناس نحو هدف مشترك، وتنمو بالممارسة في أدوار صغيرة داخل الفريق."),
        "research": (
            "Research skills help you find reliable information and make decisions based on evidence.",
            "مهارات البحث تساعدك على إيجاد معلومات موثوقة واتخاذ قرارات مبنية على الأدلة."),
        "critical_thinking": (
            "Critical thinking helps you question assumptions and judge information before acting on it.",
            "التفكير النقدي يساعدك على مساءلة الافتراضات وتقييم المعلومات قبل التصرف بناءً عليها."),
        "teamwork": (
            "Teamwork is part of almost every job, and employers value people who collaborate and reliably do their part.",
            "العمل الجماعي جزء من كل وظيفة تقريباً، وأصحاب العمل يقدّرون من يتعاون وينجز دوره بانتظام."),
        "digital_skills": (
            "Digital skills make you productive with the tools every modern workplace uses.",
            "المهارات الرقمية تجعلك منتجاً مع الأدوات التي يستخدمها كل مكان عمل حديث."),
        "mix": (
            "You paired a people-oriented skill with an analytical or technical one. This mix is valued because real projects need both.",
            "جمعت بين مهارة تتعلق بالناس ومهارة تحليلية أو تقنية. هذا المزيج مطلوب لأن المشاريع الحقيقية تحتاج إلى الاثنين."),
        "people": (
            "Both of your choices are people-oriented. Adding a technical or analytical skill later would widen your options.",
            "اختياراك كلاهما يتعلق بالتعامل مع الناس. إضافة مهارة تقنية أو تحليلية لاحقاً ستوسّع خياراتك."),
        "tech": (
            "Both of your choices are technical or analytical. Adding communication or teamwork would help you present and share your work.",
            "اختياراك كلاهما تقني أو تحليلي. إضافة التواصل أو العمل الجماعي سيساعدك على عرض عملك ومشاركته."),
    },
    4: {
        "internship": (
            "Internships expose you to real workplace expectations and give you contacts and references.",
            "التدريب يعرّفك على توقعات بيئة العمل الحقيقية ويمنحك علاقات وجهات تزكية."),
        "student_project": (
            "Student projects let you practice teamwork and delivery in a safe setting, and give you something concrete to show.",
            "المشاريع الطلابية تتيح لك ممارسة العمل الجماعي والتسليم في بيئة آمنة، وتمنحك شيئاً ملموساً تعرضه."),
        "portfolio": (
            "A portfolio turns your skills into visible evidence. It is most convincing when it contains real work and explains your results.",
            "الـ Portfolio يحوّل مهاراتك إلى دليل مرئي. ويكون أكثر إقناعاً عندما يحتوي على أعمال حقيقية ويشرح نتائجك."),
        "volunteering": (
            "Volunteering builds responsibility and people skills and shows motivation, even if the work is outside your exact field.",
            "التطوع يبني المسؤولية ومهارات التعامل مع الناس ويُظهر الدافعية، حتى لو كان العمل خارج تخصصك بالضبط."),
        "competition": (
            "Competitions give you deadlines, feedback, and a chance to test yourself against others.",
            "المسابقات تمنحك مواعيد نهائية وتقييماً وفرصة لاختبار نفسك أمام الآخرين."),
        "real_problem": (
            "Working on a real problem shows initiative and forces you to handle unclear requirements, as in actual jobs.",
            "العمل على مشكلة واقعية يُظهر المبادرة ويجبرك على التعامل مع متطلبات غير واضحة، كما في الوظائف الحقيقية."),
        "f_document": (
            "Documenting your work lets you describe your results clearly in a CV or interview. Experience you cannot explain is hard to use.",
            "توثيق عملك يتيح لك وصف نتائجك بوضوح في السيرة الذاتية والمقابلات. الخبرة التي لا تستطيع شرحها يصعب الاستفادة منها."),
        "f_feedback": (
            "Asking for feedback speeds up growth because other people see what you miss.",
            "طلب التقييم يسرّع نموك لأن الآخرين يرون ما يفوتك."),
        "f_reflect": (
            "Reflection turns experience into learning. It works best when you also record your results and ask others for input.",
            "المراجعة تحوّل التجربة إلى تعلّم. وتكون أفضل عندما تسجّل نتائجك وتطلب رأي الآخرين."),
        "f_nothing": (
            "Without documenting, asking for feedback, or reflecting, much of an experience's value is lost. A few notes after each experience make a big difference.",
            "بدون توثيق أو طلب تقييم أو مراجعة، يضيع جزء كبير من قيمة التجربة. بضع ملاحظات بعد كل تجربة تصنع فرقاً كبيراً."),
    },
    5: {
        "questions": (
            "Meaningful questions show genuine interest and start real conversations. This is one of the most effective first moves.",
            "الأسئلة المفيدة تُظهر اهتماماً حقيقياً وتبدأ حوارات فعلية. وهي من أفضل الخطوات الأولى."),
        "introduce": (
            "A clear introduction is a good start; follow it with a question to keep the conversation going.",
            "التعريف الواضح بنفسك بداية جيدة؛ أتبعه بسؤال ليستمر الحوار."),
        "contact": (
            "Exchanging contact details is useful, but it works better after you have had a real conversation.",
            "تبادل معلومات التواصل مفيد، لكنه يعمل أفضل بعد أن يكون قد دار بينكما حوار حقيقي."),
        "linkedin": (
            "Connecting online helps; add a short personal note so the person remembers you.",
            "التواصل عبر الإنترنت مفيد؛ أضف ملاحظة شخصية قصيرة ليتذكرك الشخص."),
        "job": (
            "Asking for a job right away can feel like pressure. Building a connection first usually leads to better opportunities.",
            "طلب وظيفة مباشرة قد يبدو ضغطاً على الشخص. بناء علاقة أولاً يقود عادة إلى فرص أفضل."),
        "nothing": (
            "Missed opportunities are hard to recover. Even a short greeting can begin a professional relationship.",
            "الفرص الضائعة يصعب تعويضها. حتى تحية قصيرة قد تبدأ علاقة مهنية."),
        "m_personalized": (
            "A personalized message that refers to your conversation is what makes people remember you.",
            "الرسالة الشخصية التي تشير إلى حديثكما هي ما يجعل الناس يتذكرونك."),
        "m_generic": (
            "A generic message is better than silence, but personal details make it far more effective.",
            "الرسالة العامة أفضل من الصمت، لكن التفاصيل الشخصية تجعلها أكثر تأثيراً بكثير."),
        "m_none": (
            "Without follow-up, most new contacts fade. A brief message within a couple of days keeps the connection alive.",
            "بدون متابعة، تتلاشى معظم العلاقات الجديدة. رسالة قصيرة خلال يومين تُبقي التواصل حياً."),
    },
    6: {
        "organize": (
            "You organized the team: agreed roles and a plan. This addresses both the missing contribution and the technical disagreement, and it is what effective team members do.",
            "نظّمت الفريق: اتفقتم على الأدوار وخطة العمل. هذا يعالج غياب المشاركة والخلاف التقني معاً، وهو ما يفعله أعضاء الفريق الفعّالون."),
        "communicate": (
            "Talking to the team member first shows empathy and often reveals a fixable cause. You will still need a plan for the technical disagreement and the deadline.",
            "التحدث إلى عضو الفريق أولاً يُظهر التعاطف وغالباً يكشف سبباً يمكن حله. ستحتاج مع ذلك إلى خطة للخلاف التقني والموعد النهائي."),
        "solve": (
            "Researching the technical issue brings evidence that helps settle disagreements. You will still need to deal with the member who is not contributing.",
            "البحث في المشكلة التقنية يوفّر أدلة تساعد على حسم الخلاف. ستحتاج مع ذلك إلى التعامل مع العضو الذي لا يشارك."),
        "ignore": (
            "Ignoring the disagreement protects your own task but leaves the team exposed to the deadline. In real teams, unresolved conflict usually becomes everyone's problem.",
            "تجاهل الخلاف يحمي مهمتك لكنه يترك الفريق معرضاً لخطر الموعد النهائي. في الفرق الحقيقية، الخلاف غير المحلول يصبح عادةً مشكلة الجميع."),
    },
    7: {
        "a_strong": (
            "Relevant coursework gives employers confidence in your foundation.",
            "المقررات المرتبطة بالمجال تمنح أصحاب العمل ثقة في أساسك المعرفي."),
        "a_basic": (
            "Basic knowledge is a start; deepening it in the field you want makes a clear difference.",
            "المعرفة الأساسية بداية جيدة؛ وتعميقها في المجال الذي تريده يصنع فرقاً واضحاً."),
        "a_weak": (
            "Limited preparation is a gap employers notice; focused study can close it.",
            "الاستعداد المحدود فجوة يلاحظها أصحاب العمل؛ والدراسة المركّزة قادرة على سدّها."),
        "p_projects": (
            "Completed projects are the strongest evidence you can offer, because they show what you can do.",
            "المشاريع المنجزة هي أقوى دليل تقدمه لأنها تُظهر ما تستطيع فعله."),
        "p_some": (
            "A few activities show interest; turning them into documented projects strengthens your case.",
            "بضعة أنشطة تُظهر اهتمامك؛ وتحويلها إلى مشاريع موثّقة يقوّي موقفك."),
        "p_none": (
            "Little practical experience is common among students, but it is the first thing to start building.",
            "قلة الخبرة العملية شائعة بين الطلاب، لكنها أول ما ينبغي البدء ببنائه."),
        "s_strong": (
            "Showing strong skills with concrete examples makes your claim credible.",
            "إظهار مهارات قوية بأمثلة ملموسة يجعل كلامك موثوقاً."),
        "s_developing": (
            "Saying you are still developing skills is honest; showing your progress and plan makes it convincing.",
            "قولك إنك ما زلت تطوّر مهاراتك صادق؛ وعرض تقدمك وخطتك يجعله مقنعاً."),
        "n_strong": (
            "Clear communication and teamwork matter in every role, and stories of real collaboration back them up.",
            "التواصل الواضح والعمل الجماعي مهمان في كل وظيفة، وقصص التعاون الحقيقية تدعمهما."),
        "n_developing": (
            "Improving communication and teamwork is a realistic goal; group projects are a good place to practice.",
            "تحسين التواصل والعمل الجماعي هدف واقعي؛ والمشاريع الجماعية مكان جيد للتدرّب."),
        "closing": (
            "Real applications are decided by the whole picture: knowledge, experience, skills, and communication together.",
            "تُحسم الطلبات الحقيقية بالصورة الكاملة: المعرفة والخبرة والمهارات والتواصل معاً."),
    },
}

_PEOPLE_SKILLS = {"communication", "leadership", "teamwork"}
_L2_TOP_ORDER = ("academic", "practical", "skills", "networking")


def feedback_keys(level, answer):
    """Deterministic list of FEEDBACK[level] keys for a saved answer."""
    if level == 1:
        return [answer["path"]]

    if level == 2:
        hours = answer
        keys = []
        top = max(_L2_TOP_ORDER, key=lambda c: (hours[c], -_L2_TOP_ORDER.index(c)))
        spread = max(hours[c] for c in _L2_TOP_ORDER) - min(hours[c] for c in _L2_TOP_ORDER)
        keys.append("balanced" if spread <= 2 else f"top_{top}")
        for c in _L2_TOP_ORDER:
            if hours[c] == 0:
                keys.append(f"zero_{c}")
                break
        return keys

    if level == 3:
        skills = answer["skills"]
        people = sum(1 for s in skills if s in _PEOPLE_SKILLS)
        mix = "mix" if people == 1 else ("people" if people == 2 else "tech")
        return list(skills) + [mix]

    if level == 4:
        return [answer["opportunity"], "f_" + answer["followup"]]

    if level == 5:
        return [answer["action"], "m_" + answer["message"]]

    if level == 6:
        return [answer["response"]]

    if level == 7:
        return [
            "a_" + answer["academic"],
            "p_" + answer["practical"],
            "s_" + answer["skills"],
            "n_" + answer["networking"],
            "closing",
        ]
    return []


def build_feedback(level, answer, lang):
    """List of short lesson paragraphs for the saved answer, in `lang`."""
    return [pick(FEEDBACK[level][k], lang) for k in feedback_keys(level, answer)]


# ====================================================== Career Reality Check
STRONG_CAT = {
    "academic": (
        "Your academic foundation is solid. You show that you value knowledge and preparation.",
        "أساسك الأكاديمي متين. أنت تُظهر أنك تقدّر المعرفة والاستعداد."),
    "practical": (
        "You show a strong practical orientation, choosing hands-on experience and real work.",
        "تُظهر توجهاً عملياً قوياً، فتختار الخبرة التطبيقية والعمل الحقيقي."),
    "skills": (
        "You made good choices about developing the skills employers look for.",
        "اتخذت قرارات جيدة في تطوير المهارات التي يبحث عنها أصحاب العمل."),
    "networking": (
        "You handle relationships and teamwork well, which often turns opportunities into offers.",
        "تتعامل جيداً مع العلاقات والعمل الجماعي، وهذا غالباً ما يحوّل الفرص إلى عروض."),
}
RELATIVE_STRONG = (
    "{cat} was your strongest area in this game. Keep building on it.",
    "{cat} كان أقوى مجالاتك في هذه اللعبة. واصل البناء عليه.")

IMPROVE_CAT = {
    "academic": (
        "Academic Development has room to grow. Strengthen your knowledge in your field and connect it to real applications.",
        "التطور الأكاديمي لديك قابل للنمو. قوِّ معرفتك في مجالك واربطها بتطبيقات حقيقية."),
    "practical": (
        "Practical Experience needs more attention. Employers look for evidence that you can do the work: projects, internships, or volunteering.",
        "الخبرة العملية تحتاج مزيداً من الاهتمام. يبحث أصحاب العمل عن دليل على قدرتك على العمل: مشاريع أو تدريب أو تطوع."),
    "skills": (
        "Skills Development needs more attention. Choose a few relevant skills and practice them deliberately.",
        "تطوير المهارات يحتاج مزيداً من الاهتمام. اختر بضع مهارات مناسبة ومارسها بشكل مقصود."),
    "networking": (
        "Networking & Teamwork needs more attention. Professional relationships and collaboration are learned by doing.",
        "العلاقات والعمل الجماعي يحتاجان مزيداً من الاهتمام. العلاقات المهنية والتعاون يُتعلّمان بالممارسة."),
}
IMPROVE_NEXT_LEVEL = (
    "You scored well across the board. To go further, focus on {cat}, your lowest area compared with its maximum.",
    "نتيجتك جيدة في جميع المجالات. للتقدّم أكثر، ركّز على {cat}، وهو أدنى مجالاتك مقارنةً بحدّه الأقصى.")

SIGNAL_POS = {
    "documented": (
        "After gaining experience you chose to document your work or ask for feedback, which turns experience into evidence.",
        "بعد اكتساب الخبرة اخترت توثيق عملك أو طلب التقييم، وهذا يحوّل الخبرة إلى دليل."),
    "hands_on": (
        "You chose a hands-on route to gain experience (internship, project, competition, or real-world problem).",
        "اخترت طريقاً عملياً لاكتساب الخبرة (تدريب أو مشروع أو مسابقة أو مشكلة واقعية)."),
    "personal_follow": (
        "You followed up with a personalized message, which helps people remember you.",
        "تابعت برسالة شخصية، وهذا يساعد الناس على تذكّرك."),
    "asks_questions": (
        "You started a networking conversation with meaningful questions.",
        "بدأت حواراً مهنياً بأسئلة مفيدة."),
    "team_action": (
        "You took constructive action in a team conflict by organizing or by talking to the person involved.",
        "تصرفت بشكل بنّاء في خلاف الفريق، إما بالتنظيم أو بالتحدث مع الشخص المعني."),
    "projects_done": (
        "You described completed projects as evidence of your ability.",
        "ذكرت مشاريع منجزة كدليل على قدرتك."),
}
SIGNAL_GAP = {
    "no_followup": (
        "After gaining experience you did not plan to document, reflect, or ask for feedback, so much of the learning can be lost.",
        "بعد اكتساب الخبرة لم تخطط للتوثيق أو المراجعة أو طلب التقييم، وقد يضيع جزء كبير من التعلّم."),
    "weak_follow_net": (
        "Your follow-up after meeting a professional was missing or generic. Personalized follow-ups make a difference.",
        "كانت متابعتك بعد لقاء مهني غائبة أو عامة. المتابعة الشخصية تصنع فرقاً."),
    "job_first": (
        "When meeting professionals you chose to ask for a job at once or to do nothing. Building rapport first usually works better.",
        "عند لقاء مهنيين اخترت طلب وظيفة فوراً أو عدم فعل شيء. بناء علاقة أولاً يعمل عادةً بشكل أفضل."),
    "conflict_ignored": (
        "You avoided addressing a team conflict, which can hurt both the project and relationships.",
        "تجنّبت معالجة خلاف في الفريق، وقد يضر هذا بالمشروع وبالعلاقات."),
    "thin_prep": (
        "For the final opportunity you described limited academic preparation or limited practical experience.",
        "في الفرصة الأخيرة وصفت استعداداً أكاديمياً محدوداً أو خبرة عملية محدودة."),
    "zero_net_time": (
        "You gave no time to networking in your weekly plan.",
        "لم تخصص وقتاً لبناء العلاقات في خطة أسبوعك."),
}

STEPS = {
    "acad_1": (
        ("Set a weekly study routine", "ضع روتيناً دراسياً أسبوعياً"),
        ("Block two or three fixed study sessions each week for the core courses of your field, and review one topic in more depth each week.",
         "خصص جلستين أو ثلاث جلسات دراسة ثابتة أسبوعياً لمقررات تخصصك الأساسية، وراجع موضوعاً واحداً بعمق أكبر كل أسبوع.")),
    "acad_2": (
        ("Apply one course concept", "طبّق مفهوماً من أحد مقرراتك"),
        ("Pick one concept from a current course and apply it to a small real task, such as a mini analysis, a short report, or a prototype.",
         "اختر مفهوماً من مقرر تدرسه وطبّقه على مهمة صغيرة حقيقية، مثل تحليل مصغّر أو تقرير قصير أو نموذج أولي.")),
    "prac_1": (
        ("Build and publish a small project", "ابنِ مشروعاً صغيراً وانشره"),
        ("Choose a small project related to your field, finish it, document it, and publish it in a portfolio (for example on GitHub or a personal page).",
         "اختر مشروعاً صغيراً مرتبطاً بمجالك، وأنجزه ووثّقه وانشره في Portfolio (مثلاً على GitHub أو صفحة شخصية).")),
    "prac_2": (
        ("Apply for an internship or volunteer role", "قدّم على تدريب أو عمل تطوعي"),
        ("Apply for at least one internship, volunteer role, or student team this month, even if it is small.",
         "قدّم على فرصة تدريب أو تطوع أو فريق طلابي واحدة على الأقل هذا الشهر، حتى لو كانت صغيرة.")),
    "skill_1": (
        ("Pick one target skill", "اختر مهارة واحدة مستهدفة"),
        ("Choose one skill relevant to the career you want and follow a structured course or tutorial series for it over four weeks.",
         "اختر مهارة واحدة مرتبطة بالمهنة التي تريدها، وتابع دورة أو سلسلة دروس منظمة لها خلال أربعة أسابيع.")),
    "skill_2": (
        ("Practice the skill on a real task", "مارس المهارة على مهمة حقيقية"),
        ("Use your skill in a mini-project and note what you can now do that you could not before.",
         "استخدم مهارتك في مشروع مصغّر ودوّن ما أصبحت قادراً عليه ولم تكن تستطيعه من قبل.")),
    "net_1": (
        ("Attend a professional event", "احضر فعالية مهنية"),
        ("Attend one professional event or workshop, prepare two questions, and follow up with someone you meet within two days.",
         "احضر فعالية أو ورشة مهنية واحدة، وجهّز سؤالين، وتابع مع شخص تقابله خلال يومين.")),
    "net_2": (
        ("Strengthen your teamwork", "عزّز عملك الجماعي"),
        ("Join a group project, club, or student team and take a clear role, so you practice communication and shared responsibility.",
         "انضم إلى مشروع جماعي أو نادٍ أو فريق طلابي وتولَّ دوراً واضحاً لتتدرب على التواصل والمسؤولية المشتركة.")),
    "beh_follow": (
        ("Document your work and ask for feedback", "وثّق عملك واطلب التقييم"),
        ("After your next project or activity, write a short summary of what you did and the results, and ask one person for feedback.",
         "بعد مشروعك أو نشاطك القادم، اكتب ملخصاً قصيراً لما فعلته ونتائجه، واطلب رأي شخص واحد.")),
    "beh_message": (
        ("Write personalized follow-ups", "اكتب رسائل متابعة شخصية"),
        ("After meeting someone, send a short message within two days that mentions something specific from your conversation.",
         "بعد لقاء شخص ما، أرسل رسالة قصيرة خلال يومين تذكر فيها شيئاً محدداً من حديثكما.")),
    "beh_conflict": (
        ("Practice resolving team conflict", "تدرّب على حل خلافات الفريق"),
        ("In your next group task, raise problems early, listen to each person, and agree on tasks and deadlines in writing.",
         "في مهمتك الجماعية القادمة، اطرح المشكلات مبكراً، واستمع لكل شخص، واتفقوا كتابةً على المهام والمواعيد.")),
    "beh_rapport": (
        ("Start with conversation, not requests", "ابدأ بالحوار لا بالطلبات"),
        ("When you meet professionals, begin with questions about their work and ask for advice before you ask for opportunities.",
         "عند لقاء المهنيين، ابدأ بأسئلة عن عملهم واطلب النصيحة قبل أن تطلب الفرص.")),
}

_CAT_STEPS = {
    "academic": ("acad_1", "acad_2"),
    "practical": ("prac_1", "prac_2"),
    "skills": ("skill_1", "skill_2"),
    "networking": ("net_1", "net_2"),
}
_GAP_STEP = {
    "no_followup": "beh_follow",
    "weak_follow_net": "beh_message",
    "job_first": "beh_rapport",
    "conflict_ignored": "beh_conflict",
}

STRONG_THRESHOLD = 0.70
WEAK_THRESHOLD = 0.60


def _signals(answers):
    """answers: {level: answer_dict}. Returns (positive_keys, gap_keys)."""
    pos, gap = [], []
    a4, a5, a6, a7, a2 = (answers.get(i) for i in (4, 5, 6, 7, 2))

    if a4:
        if a4["followup"] in ("document", "feedback"):
            pos.append("documented")
        if a4["opportunity"] in ("internship", "student_project", "competition", "real_problem"):
            pos.append("hands_on")
        if a4["followup"] == "nothing":
            gap.append("no_followup")
    if a5:
        if a5["message"] == "personalized":
            pos.append("personal_follow")
        elif a5["message"] in ("none", "generic"):
            gap.append("weak_follow_net")
        if a5["action"] == "questions":
            pos.append("asks_questions")
        elif a5["action"] in ("job", "nothing"):
            gap.append("job_first")
    if a6:
        if a6["response"] in ("organize", "communicate"):
            pos.append("team_action")
        elif a6["response"] == "ignore":
            gap.append("conflict_ignored")
    if a7:
        if a7["practical"] == "projects":
            pos.append("projects_done")
        if a7["academic"] == "weak" or a7["practical"] == "none":
            gap.append("thin_prep")
    if a2 and a2.get("networking", 1) == 0:
        gap.append("zero_net_time")
    return pos, gap


def build_report(scores, answers):
    """
    Build the language-neutral Career Reality Check from actual scores and
    answers. Deterministic: no randomness; ties are broken by category order.

    scores:  {"academic": int, "practical": int, "skills": int, "networking": int}
    answers: {level_number: answer_dict}
    """
    order = {c: i for i, c in enumerate(CATEGORIES)}
    pct = {c: scores[c] / CATEGORY_MAX[c] for c in CATEGORIES}

    best_first = sorted(CATEGORIES, key=lambda c: (-pct[c], order[c]))
    worst_first = sorted(CATEGORIES, key=lambda c: (pct[c], order[c]))

    strong_cats = [c for c in best_first if pct[c] >= STRONG_THRESHOLD][:2]
    relative = False
    if not strong_cats:
        strong_cats = [best_first[0]]
        relative = True

    weak_cats = [c for c in worst_first if pct[c] < WEAK_THRESHOLD][:2]
    next_level = False
    if not weak_cats:
        weak_cats = [worst_first[0]]
        next_level = True

    pos, gap = _signals(answers)

    # Next three steps: weakest areas first, then behaviour gaps, then fill up.
    candidates = [_CAT_STEPS[c][0] for c in worst_first if c in weak_cats]
    candidates += [_GAP_STEP[g] for g in gap if g in _GAP_STEP]
    candidates += [_CAT_STEPS[c][1] for c in worst_first if c in weak_cats]
    candidates += [_CAT_STEPS[c][0] for c in worst_first]
    candidates += [_CAT_STEPS[c][1] for c in worst_first]
    steps = []
    for key in candidates:
        if key not in steps:
            steps.append(key)
        if len(steps) == 3:
            break

    return {
        "v": 1,
        "scores": {c: int(scores[c]) for c in CATEGORIES},
        "total": int(sum(scores[c] for c in CATEGORIES)),
        "strong_cats": strong_cats,
        "strong_relative": relative,
        "weak_cats": weak_cats,
        "weak_next_level": next_level,
        "signals_pos": pos[:2],
        "signals_gap": gap[:2],
        "steps": steps,
    }


def render_report(data, lang):
    """Turn the stored language-neutral report into display text."""
    name = lambda c: pick(CATEGORY_NAME[c], lang)

    profile = [{
        "key": c,
        "name": name(c),
        "score": data["scores"][c],
        "max": CATEGORY_MAX[c],
        "percent": round(100 * data["scores"][c] / CATEGORY_MAX[c]),
    } for c in CATEGORIES]

    strengths = []
    for c in data["strong_cats"]:
        if data["strong_relative"]:
            strengths.append(pick(RELATIVE_STRONG, lang).format(cat=name(c)))
        else:
            strengths.append(pick(STRONG_CAT[c], lang))
    strengths += [pick(SIGNAL_POS[k], lang) for k in data["signals_pos"]]

    improve = []
    for c in data["weak_cats"]:
        if data["weak_next_level"]:
            improve.append(pick(IMPROVE_NEXT_LEVEL, lang).format(cat=name(c)))
        else:
            improve.append(pick(IMPROVE_CAT[c], lang))
    improve += [pick(SIGNAL_GAP[k], lang) for k in data["signals_gap"]]

    steps = [{
        "title": pick(STEPS[k][0], lang),
        "detail": pick(STEPS[k][1], lang),
    } for k in data["steps"]]

    return {"profile": profile, "strengths": strengths,
            "improve": improve, "steps": steps}
