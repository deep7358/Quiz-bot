
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''
    # If there's no current question, skip recording (first interaction)
    if current_question_id is None:
        return True, ""
    
    # Validate that the answer is not empty
    if not answer or not answer.strip():
        return False, "Please provide an answer."
    
    # Store the answer in session with question_id as key
    if 'answers' not in session:
        session['answers'] = {}
    
    session['answers'][str(current_question_id)] = answer.strip()
    session.save()
    
    return True, ""


def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    '''
    # If no current question, start with the first one
    if current_question_id is None:
        next_question_id = 0
    else:
        next_question_id = current_question_id + 1
    
    # Check if we've reached the end of the question list
    if next_question_id >= len(PYTHON_QUESTION_LIST):
        return None, None
    
    # Get the question from the list
    question_data = PYTHON_QUESTION_LIST[next_question_id]
    
    # Format the question with options
    formatted_question = f"{question_data['question_text']}\n\nOptions:\n"
    for idx, option in enumerate(question_data['options'], 1):
        formatted_question += f"{idx}. {option}\n"
    
    return formatted_question, next_question_id


def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''
    # Get stored answers from session
    answers = session.get('answers', {})
    
    # Calculate score
    correct_count = 0
    total_questions = len(PYTHON_QUESTION_LIST)
    
    for question_id in range(total_questions):
        user_answer = answers.get(str(question_id), "").strip()
        correct_answer = PYTHON_QUESTION_LIST[question_id]['answer']
        
        # Check if the user's answer matches the correct answer
        if user_answer.lower() == correct_answer.lower():
            correct_count += 1
    
    # Calculate percentage
    percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0
    
    # Create final response message
    final_message = f"Quiz completed! You answered {correct_count} out of {total_questions} questions correctly.\n"
    final_message += f"Your score: {percentage:.1f}%\n\n"
    
    if percentage >= 80:
        final_message += "Excellent work! You have a great understanding of Python basics."
    elif percentage >= 60:
        final_message += "Good job! Keep practicing to improve your Python skills."
    elif percentage >= 40:
        final_message += "Not bad! Review the topics and try again to improve your score."
    else:
        final_message += "Keep learning! Python takes practice. Review the basics and try again."
    
    return final_message
