# # chatbot/flow/chatbot_flow.py
# """
# PROFESSIONAL HR ONBOARDING CHATBOT FLOW
# Corporate professional tone - No emojis
# Smart resume logic with completion status
# """

# import re
# import logging
# from typing import Dict, Any, List, Optional
# from sqlalchemy.ext.asyncio import AsyncSession
# from datetime import date

# from chatbot.db import crud
# from chatbot.schemas.chatbot import (
#     ChatMessage,
#     PersonalDetailsUpdate,
#     NomineeCreate,
#     DependentCreate
# )

# logger = logging.getLogger(__name__)


# class ChatbotFlow:
#     """
#     Professional chatbot flow engine
#     Corporate tone, smart resume logic, summary cards
#     """

#     def __init__(self, db: AsyncSession):
#         self.db = db

#     # =====================================================================
#     # MAIN ROUTER WITH PROPER ERROR HANDLING
#     # =====================================================================

#     async def process_message(
#         self,
#         session,
#         user_message: str,
#         message_data: Dict = None
#     ) -> Dict[str, Any]:
#         """
#         Main message processing router with proper error handling
#         """
#         logger.info(f"[FLOW] Session {session.session_id} | Step: {session.current_step} | Message: {user_message}")

#         # Save incoming user message
#         await crud.save_chatbot_message(
#             self.db, session.session_id, "user", user_message
#         )

#         # Handle structured messages from frontend (if any)
#         if message_data:
#             try:
#                 msg_type = message_data.get("message")
                
#                 if msg_type == "update_personal_details":
#                     return await self._handle_structured_personal_update(session, message_data)
#                 elif msg_type == "update_bank_details":
#                     return await self._handle_structured_bank_update(session, message_data)
#                 elif msg_type == "update_nominees":
#                     return await self._handle_structured_nominees_update(session, message_data)
#                 elif msg_type == "update_dependents":
#                     return await self._handle_structured_dependents_update(session, message_data)
                    
#             except Exception as e:
#                 logger.exception("Error handling structured message")
#                 return self._response(
#                     "Error processing your input. Please try again.",
#                     session.current_step
#                 )

#         # Route to step handler
#         handlers = {
#             "precheck": self._step_precheck,
#             "collect_fullname": self._step_collect_fullname,
#             "collect_block1": self._step_collect_block1,
#             "confirm_block1": self._step_confirm_block1,
#             "collect_block2": self._step_collect_block2,
#             "collect_bank": self._step_collect_bank,
#             "nominee_intro": self._step_nominee_intro,
#             "collect_nominee": self._step_collect_nominee,
#             "dependent_intro": self._step_dependent_intro,
#             "collect_dependent": self._step_collect_dependent,
#             "final_confirmation": self._step_final_confirmation,
#             "completed": self._step_completed,
#             "resume_summary": self._step_resume_summary,
#         }

#         handler = handlers.get(session.current_step, self._step_unknown)
        
#         try:
#             response = await handler(session, user_message)
#             logger.info(f"[FLOW] Session {session.session_id} | Next: {response['next_step']}")
#             return response
            
#         except Exception as e:
#             logger.error(f"Error in step {session.current_step}: {e}")
#             return self._response(
#                 "I didn't understand that. Please try again or use the provided options.",
#                 session.current_step
#             )

#     # =====================================================================
#     # UTILITY METHODS
#     # =====================================================================

#     def _response(
#         self, 
#         text: str, 
#         next_step: str,
#         quick: Optional[List[str]] = None,
#         message_type: str = "text"
#     ) -> Dict[str, Any]:
#         """Create standard bot response"""
#         return {
#             "messages": [ChatMessage(
#                 sender="bot",
#                 type=message_type,
#                 text=text,
#                 quickReplies=quick or []
#             )],
#             "next_step": next_step
#         }

#     def _val_date(self, date_str: str) -> bool:
#         """Validate YYYY-MM-DD format"""
#         return bool(re.match(r'^\d{4}-\d{2}-\d{2}$', date_str))

#     def _val_pan(self, pan: str) -> bool:
#         """Validate PAN format: ABCDE1234F"""
#         return bool(re.match(r'^[A-Z]{5}\d{4}[A-Z]{1}$', pan.upper()))

#     def _val_aadhar(self, aadhar: str) -> bool:
#         """Validate Aadhar: 12 digits"""
#         clean = aadhar.replace(' ', '').replace('-', '')
#         return len(clean) == 12 and clean.isdigit()

#     def _val_ifsc(self, ifsc: str) -> bool:
#         """Validate IFSC: 11 characters"""
#         return len(ifsc.strip()) == 11

#     def _val_address(self, address: str) -> bool:
#         """Validate address ends with 6-digit PIN"""
#         return bool(re.search(r'\b\d{6}\b\s*$', address.strip()))
    
#     # =====================================================================
#     # STEP 0: PRECHECK WITH SMART RESUME LOGIC
#     # =====================================================================

#     async def _step_precheck(self, session, message) -> Dict[str, Any]:
#         """
#         Smart precheck with completion status and resume logic
#         """
#         # Get candidate info
#         candidate = await crud.get_candidate(self.db, session.candidate_id)
#         if not candidate:
#             return self._response(
#                 "Candidate not found. Please contact support.",
#                 "completed"
#             )

#         # Get completion status
#         completion_status = await crud.get_onboarding_completion_status(
#             self.db, session.candidate_id
#         )

#         # Check if onboarding is 100% complete
#         if completion_status["overall_complete"]:
#             await crud.update_session_step(self.db, session.session_id, "completed")
#             return self._response(
#                 f"Hello {candidate.first_name}. All your onboarding details have been completed and submitted.\n\n"
#                 "If you need to make any changes, please contact HR at hr@sedin.com.",
#                 "completed"
#             )

#         # Check if we have substantial data (personal + bank complete)
#         personal_details = await crud.get_personal_details(self.db, session.candidate_id)
        
#         has_basic_data = (
#             personal_details and 
#             personal_details.full_name_as_per_aadhar and
#             personal_details.dob and
#             personal_details.gender and
#             personal_details.aadhar_no and
#             personal_details.pan_no and
#             personal_details.bank_acc_no and
#             personal_details.ifsc_code
#         )

#         if has_basic_data:
#             # Show resume summary with existing data
#             await crud.update_session_step(self.db, session.session_id, "resume_summary")
#             return await self._show_resume_summary(session)

#         # New user or minimal data - start normal flow
#         personal = await crud.get_personal_details(self.db, session.candidate_id)
#         if not personal:
#             personal = await crud.init_personal_details(self.db, session.candidate_id)

#         # Check if full_name exists
#         if not personal.full_name_as_per_aadhar:
#             await crud.update_session_step(self.db, session.session_id, "collect_fullname")
#             return self._response(
#                 f"Welcome to SEDIN Technologies onboarding process {candidate.first_name}.\n\n"
#                 "Let's start by collecting your personal details.\n\n"
#                 "Please enter your Full Name as per Aadhar:",
#                 "collect_fullname"
#             )

#         # Continue normal flow
#         await crud.update_session_step(self.db, session.session_id, "collect_block1")
#         return self._response(
#             f"Hello {candidate.first_name}. Let's verify your basic personal details.\n\n"
#             "Please provide your Date of Birth (YYYY-MM-DD):",
#             "collect_block1"
#         )

#     # =====================================================================
#     # NEW: RESUME SUMMARY STEP
#     # =====================================================================

#     async def _step_resume_summary(self, session, message) -> Dict[str, Any]:
#         """
#         Show summary of existing data and ask for confirmation or edit
#         """
#         if message.lower().strip() in ["confirm", "yes", "correct", "continue"]:
#             # Check what's missing and proceed accordingly
#             completion_status = await crud.get_onboarding_completion_status(
#                 self.db, session.candidate_id
#             )

#             if not completion_status["nominees_complete"]:
#                 await crud.update_session_step(self.db, session.session_id, "nominee_intro")
#                 candidate = await crud.get_candidate(self.db, session.candidate_id)
#                 return self._response(
#                     f"Thank you for confirming your details {candidate.first_name}.\n\n"
#                     "Now we need your nominee details for insurance.\n\n"
#                     "You can add 1 to 3 nominees. Total proportion must equal 100%.\n\n"
#                     "How many nominees would you like to add? (1-3)",
#                     "nominee_intro"
#                 )
#             elif completion_status["nominees_complete"]:
#                 await crud.update_session_step(self.db, session.session_id, "dependent_intro")
#                 candidate = await crud.get_candidate(self.db, session.candidate_id)
#                 return self._response(
#                     f"Thank you for confirming your details {candidate.first_name}.\n\n"
#                     "Now let's add your dependents for insurance coverage.\n\n"
#                     "Rules:\n"
#                     "• You can add 0 to 5 dependents\n"
#                     "• Only 1 spouse allowed\n"
#                     "• Either (Father + Mother) OR (Father-in-law + Mother-in-law)\n"
#                     "• Up to 2 children\n"
#                     "• You are automatically included as 'Self'\n\n"
#                     "How many dependents would you like to add? (0-5)",
#                     "dependent_intro"
#                 )
#             else:
#                 # Everything complete, show final confirmation
#                 return await self._show_final_summary(session)

#         elif message.lower().strip() in ["edit", "no", "correct", "change"]:
#             # Start editing from personal details
#             await crud.update_session_step(self.db, session.session_id, "collect_block1")
#             return self._response(
#                 "Let's review and update your personal details.\n\n"
#                 "Please provide your Date of Birth (YYYY-MM-DD) for verification:",
#                 "collect_block1"
#             )
#         else:
#             # Show summary again
#             return await self._show_resume_summary(session)

#     async def _show_resume_summary(self, session) -> Dict[str, Any]:
#         """
#         Generate professional summary of existing data
#         """
#         candidate = await crud.get_candidate(self.db, session.candidate_id)
#         personal = await crud.get_personal_details(self.db, session.candidate_id)
#         nominees = await crud.get_nominees(self.db, session.candidate_id)
#         dependents = await crud.get_dependents(self.db, session.candidate_id)
#         completion_status = await crud.get_onboarding_completion_status(self.db, session.candidate_id)

#         summary_lines = [
#             f"Welcome back {candidate.first_name}.",
#             "",
#             "CURRENT DETAILS SUMMARY",
#             "=" * 40,
#             "",
#             "PERSONAL INFORMATION",
#             f"• Full Name: {personal.full_name_as_per_aadhar or 'Not provided'}",
#             f"• Date of Birth: {personal.dob or 'Not provided'}",
#             f"• Gender: {personal.gender or 'Not provided'}",
#             f"• Aadhar: {personal.aadhar_no or 'Not provided'}",
#             f"• PAN: {personal.pan_no or 'Not provided'}",
#             "",
#             "BANK DETAILS",
#             f"• Account Number: {personal.bank_acc_no or 'Not provided'}",
#             f"• IFSC Code: {personal.ifsc_code or 'Not provided'}",
#             "",
#             "NOMINEES",
#             f"• Count: {len(nominees)}",
#             "",
#             "DEPENDENTS", 
#             f"• Count: {len(dependents)}",
#             "",
#             "COMPLETION STATUS",
#         ]

#         # Add completion status
#         if completion_status["personal_details_complete"]:
#             summary_lines.append("• Personal Details: Complete")
#         else:
#             summary_lines.append("• Personal Details: Incomplete")

#         if completion_status["nominees_complete"]:
#             summary_lines.append("• Nominees: Complete")
#         else:
#             summary_lines.append("• Nominees: Incomplete")

#         summary_lines.extend([
#             "",
#             "=" * 40,
#             "",
#             "Are these details correct?",
#         ])

#         return self._response(
#             "\n".join(summary_lines),
#             "resume_summary",
#             quick=["Confirm and Continue", "Edit Details"]
#         )




#     # =====================================================================
#     # STEP 1: COLLECT FULL NAME (BLOCK 0)
#     # =====================================================================

#     async def _step_collect_fullname(self, session, message) -> Dict[str, Any]:
#         """
#         Collect full_name_as_per_aadhar
#         """
#         name = message.strip()
        
#         if not name or len(name) < 2:
#             return self._response(
#                 "Please enter a valid full name (at least 2 characters):",
#                 "collect_fullname"
#             )

#         # Save full name
#         await crud.upsert_personal_details(
#             self.db,
#             session.candidate_id,
#             PersonalDetailsUpdate(full_name_as_per_aadhar=name)
#         )

#         # Move to Block 1
#         await crud.update_session_step(self.db, session.session_id, "collect_block1")
        
#         return self._response(
#             f"Thank you. Now let's collect your core personal details.\n\n"
#             "Please enter your Date of Birth (YYYY-MM-DD):",
#             "collect_block1"
#         )

#     # =====================================================================
#     # STEP 2: COLLECT BLOCK 1 (4 MANDATORY FIELDS)
#     # =====================================================================

#     async def _step_collect_block1(self, session, message) -> Dict[str, Any]:
#         """
#         Collect: dob → gender → aadhar → pan
#         Professional tone, no emojis
#         """
#         state = session.state or {}
#         current_field = state.get("block1_field", "dob")

#         # ----------------------------------------
#         # DOB
#         # ----------------------------------------
#         if current_field == "dob":
#             if not self._val_date(message):
#                 return self._response(
#                     "Date must be in YYYY-MM-DD format.\n"
#                     "Example: 1995-05-15\n\n"
#                     "Please enter your Date of Birth:",
#                     "collect_block1"
#                 )

#             # Age validation
#             try:
#                 dob = date.fromisoformat(message)
#                 age = (date.today() - dob).days // 365
#                 if age < 18 or age > 100:
#                     return self._response(
#                         "Age must be between 18 and 100 years.\n\n"
#                         "Please enter a valid Date of Birth:",
#                         "collect_block1"
#                     )
#             except:
#                 return self._response(
#                     "Invalid date. Please use YYYY-MM-DD format:",
#                     "collect_block1"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(dob=message)
#             )

#             state["block1_field"] = "gender"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Date of Birth saved.\n\n"
#                 "Please enter your Gender:",
#                 "collect_block1",
#                 quick=["Male", "Female", "Other"]
#             )

#         # ----------------------------------------
#         # GENDER
#         # ----------------------------------------
#         if current_field == "gender":
#             gender = message.strip().lower()
#             if gender not in ["male", "female", "other"]:
#                 return self._response(
#                     "Please select a valid gender:",
#                     "collect_block1",
#                     quick=["Male", "Female", "Other"]
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(gender=gender.capitalize())
#             )

#             state["block1_field"] = "aadhar"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Gender saved.\n\n"
#                 "Please enter your Aadhar Number (12 digits):",
#                 "collect_block1"
#             )

#         # ----------------------------------------
#         # AADHAR
#         # ----------------------------------------
#         if current_field == "aadhar":
#             if not self._val_aadhar(message):
#                 return self._response(
#                     "Aadhar must be exactly 12 digits.\n"
#                     "Example: 123456789012\n\n"
#                     "Please enter your Aadhar Number:",
#                     "collect_block1"
#                 )

#             clean_aadhar = message.replace(' ', '').replace('-', '')
#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(aadhar_no=clean_aadhar)
#             )

#             state["block1_field"] = "pan"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Aadhar Number saved.\n\n"
#                 "Please enter your PAN Number:\n"
#                 "Format: ABCDE1234F",
#                 "collect_block1"
#             )

#         # ----------------------------------------
#         # PAN
#         # ----------------------------------------
#         if current_field == "pan":
#             if not self._val_pan(message):
#                 return self._response(
#                     "Invalid PAN format.\n"
#                     "PAN must be: 5 letters + 4 digits + 1 letter\n"
#                     "Example: ABCDE1234F\n\n"
#                     "Please enter your PAN Number:",
#                     "collect_block1"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(pan_no=message.upper())
#             )

#             # Block 1 complete → Move to confirmation
#             state.pop("block1_field", None)
#             await crud.update_session_state(self.db, session.session_id, state)

#             # Get details for confirmation
#             personal = await crud.get_personal_details(self.db, session.candidate_id)
            
#             summary = (
#                 "Core Personal Details:\n\n"
#                 f"Date of Birth: {personal.dob}\n"
#                 f"Gender: {personal.gender}\n"
#                 f"Aadhar Number: {personal.aadhar_no}\n"
#                 f"PAN Number: {personal.pan_no}\n\n"
#                 "Are these details correct?"
#             )

#             await crud.update_session_step(self.db, session.session_id, "confirm_block1")

#             return self._response(
#                 summary,
#                 "confirm_block1",
#                 quick=["Yes, Correct", "No, Need Correction"]
#             )

#         return self._response("Please continue with the current field.", "collect_block1")
    
#         # =====================================================================
#     # STEP 3: CONFIRM BLOCK 1 (WITH CORRECTION SUPPORT)
#     # =====================================================================

#     async def _step_confirm_block1(self, session, message) -> Dict[str, Any]:
#         """
#         Confirm Block 1 data or allow corrections
#         Professional tone
#         """
#         msg = message.lower().strip()

#         # If YES → proceed to Block 2
#         if msg in ["yes", "y", "correct", "yes, correct"]:
#             await crud.update_session_step(self.db, session.session_id, "collect_block2")
            
#             return self._response(
#                 "Thank you. Moving to extended personal details.\n\n"
#                 "Please enter your Father or Husband Name:",
#                 "collect_block2"
#             )

#         # If NO or correction request → parse corrections
#         if msg in ["no", "n", "need correction", "no, need correction"]:
#             return self._response(
#                 "Please provide corrections in this format:\n\n"
#                 "Example:\n"
#                 "dob: 1995-01-15, gender: Male, pan: ABCDE1234F\n\n"
#                 "You can correct one or multiple fields (comma separated).",
#                 "confirm_block1"
#             )

#         # Try to parse corrections
#         corrections = self._parse_field_updates(message)
        
#         if not corrections:
#             return self._response(
#                 "I couldn't understand the corrections.\n\n"
#                 "Please use this format:\n"
#                 "dob: 1995-01-15, gender: Male",
#                 "confirm_block1"
#             )

#         # Validate corrections
#         validation_errors = []
        
#         if "dob" in corrections and not self._val_date(corrections["dob"]):
#             validation_errors.append("DOB must be YYYY-MM-DD format")
        
#         if "pan_no" in corrections and not self._val_pan(corrections["pan_no"]):
#             validation_errors.append("PAN must be ABCDE1234F format")
        
#         if "aadhar_no" in corrections and not self._val_aadhar(corrections["aadhar_no"]):
#             validation_errors.append("Aadhar must be 12 digits")

#         if validation_errors:
#             return self._response(
#                 "Validation errors:\n" + "\n".join(f"• {e}" for e in validation_errors) + 
#                 "\n\nPlease correct and try again:",
#                 "confirm_block1"
#             )

#         # Apply corrections
#         try:
#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(**corrections)
#             )

#             # Show updated summary
#             personal = await crud.get_personal_details(self.db, session.candidate_id)
            
#             summary = (
#                 "Updated Details:\n\n"
#                 f"Date of Birth: {personal.dob}\n"
#                 f"Gender: {personal.gender}\n"
#                 f"Aadhar Number: {personal.aadhar_no}\n"
#                 f"PAN Number: {personal.pan_no}\n\n"
#                 "Are these correct now?"
#             )

#             return self._response(
#                 summary,
#                 "confirm_block1",
#                 quick=["Yes, Correct", "No, Need Correction"]
#             )

#         except Exception as e:
#             logger.error(f"Error applying corrections: {e}")
#             return self._response(
#                 "Error saving corrections. Please try again.",
#                 "confirm_block1"
#             )

#     # =====================================================================
#     # STEP 4: COLLECT BLOCK 2 (10 EXTENDED FIELDS)
#     # =====================================================================

#     async def _step_collect_block2(self, session, message) -> Dict[str, Any]:
#         """
#         Collect extended personal details in order
#         Professional tone
#         """
#         state = session.state or {}
#         current_field = state.get("block2_field", "father_or_husband_name")

#         # ----------------------------------------
#         # 1. FATHER OR HUSBAND NAME
#         # ----------------------------------------
#         if current_field == "father_or_husband_name":
#             name = message.strip()
#             if not name or len(name) < 2:
#                 return self._response(
#                     "Please enter a valid name (at least 2 characters):",
#                     "collect_block2"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(father_or_husband_name=name)
#             )

#             state["block2_field"] = "marital_status"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Father/Husband Name saved.\n\n"
#                 "Please select your Marital Status:",
#                 "collect_block2",
#                 quick=["Single", "Married", "Divorced", "Widowed", "Other"]
#             )

#         # ----------------------------------------
#         # 2. MARITAL STATUS
#         # ----------------------------------------
#         if current_field == "marital_status":
#             status = message.strip().lower()
#             valid = ["single", "married", "divorced", "widowed", "other"]
            
#             if status not in valid:
#                 return self._response(
#                     "Please select a valid marital status:",
#                     "collect_block2",
#                     quick=["Single", "Married", "Divorced", "Widowed", "Other"]
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(marital_status=status.capitalize())
#             )

#             state["block2_field"] = "blood_group"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Marital Status saved.\n\n"
#                 "Please enter your Blood Group:",
#                 "collect_block2",
#                 quick=["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
#             )

#         # ----------------------------------------
#         # 3. BLOOD GROUP
#         # ----------------------------------------
#         if current_field == "blood_group":
#             bg = message.upper().strip()
#             valid_bg = ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
            
#             if bg not in valid_bg:
#                 return self._response(
#                     "Please select a valid blood group:",
#                     "collect_block2",
#                     quick=["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(blood_group=bg)
#             )

#             state["block2_field"] = "emergency_contact_no"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Blood Group saved.\n\n"
#                 "Please enter your Emergency Contact Number:",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 4. EMERGENCY CONTACT NUMBER
#         # ----------------------------------------
#         if current_field == "emergency_contact_no":
#             clean = message.replace(' ', '').replace('-', '').replace('+', '')
            
#             if not clean.isdigit() or len(clean) < 10 or len(clean) > 15:
#                 return self._response(
#                     "Emergency contact must be 10-15 digits.\n\n"
#                     "Please enter a valid phone number:",
#                     "collect_block2"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(emergency_contact_no=clean)
#             )

#             state["block2_field"] = "t_shirt_size"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Emergency Contact saved.\n\n"
#                 "Please select your T-Shirt Size:",
#                 "collect_block2",
#                 quick=["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
#             )

#         # ----------------------------------------
#         # 5. T-SHIRT SIZE
#         # ----------------------------------------
#         if current_field == "t_shirt_size":
#             size = message.upper().strip()
#             valid_sizes = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
            
#             if size not in valid_sizes:
#                 return self._response(
#                     "Please select a valid T-shirt size:",
#                     "collect_block2",
#                     quick=["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(t_shirt_size=size)
#             )

#             state["block2_field"] = "address_permanent"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "T-Shirt Size saved.\n\n"
#                 "Please enter your Permanent Address:\n"
#                 "(Must end with 6-digit PIN code)\n\n"
#                 "You can type multiple lines. Send when complete.",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 6. PERMANENT ADDRESS
#         # ----------------------------------------
#         if current_field == "address_permanent":
#             if not self._val_address(message):
#                 return self._response(
#                     "Address must end with a 6-digit PIN code.\n"
#                     "Example: ... Tamil Nadu 600001\n\n"
#                     "Please enter your Permanent Address:",
#                     "collect_block2"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(address_permanent=message.strip())
#             )

#             state["block2_field"] = "address_current"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Permanent Address saved.\n\n"
#                 "Please enter your Current Residential Address:\n"
#                 "(Must end with 6-digit PIN code)\n\n"
#                 "Or type 'same' if same as permanent address.",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 7. CURRENT ADDRESS
#         # ----------------------------------------
#         if current_field == "address_current":
#             if message.lower().strip() in ["same", "same as above", "same as permanent"]:
#                 # Copy permanent address
#                 personal = await crud.get_personal_details(self.db, session.candidate_id)
#                 current_addr = personal.address_permanent
#             else:
#                 if not self._val_address(message):
#                     return self._response(
#                         "Address must end with a 6-digit PIN code.\n"
#                         "Or type 'same' if same as permanent address.\n\n"
#                         "Please enter your Current Address:",
#                         "collect_block2"
#                     )
#                 current_addr = message.strip()

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(address_current=current_addr)
#             )

#             state["block2_field"] = "pf_acc_no"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Current Address saved.\n\n"
#                 "Please enter your PF Account Number:\n"
#                 "(Type 'N/A' if you don't have one)",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 8. PF ACCOUNT NUMBER
#         # ----------------------------------------
#         if current_field == "pf_acc_no":
#             pf = message.strip()
#             value = None if pf.upper() in ["N/A", "NA", "NONE"] else pf

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(pf_acc_no=value)
#             )

#             state["block2_field"] = "uan"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "PF Account Number saved.\n\n"
#                 "Please enter your UAN (Universal Account Number):\n"
#                 "(Type 'N/A' if you don't have one)",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 9. UAN
#         # ----------------------------------------
#         if current_field == "uan":
#             uan = message.strip()
#             value = None if uan.upper() in ["N/A", "NA", "NONE"] else uan

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(uan=value)
#             )

#             state["block2_field"] = "date_exit"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "UAN saved.\n\n"
#                 "Please enter your Date of Exit from Previous Company:\n"
#                 "Format: YYYY-MM-DD\n"
#                 "(Type 'N/A' if not applicable)",
#                 "collect_block2"
#             )

#         # ----------------------------------------
#         # 10. DATE OF EXIT
#         # ----------------------------------------
#         if current_field == "date_exit":
#             exit_date = message.strip()
            
#             if exit_date.upper() in ["N/A", "NA", "NONE"]:
#                 value = None
#             else:
#                 if not self._val_date(exit_date):
#                     return self._response(
#                         "Date must be in YYYY-MM-DD format or 'N/A'.\n\n"
#                         "Please enter Date of Exit:",
#                         "collect_block2"
#                     )
                
#                 # Check date is not in future
#                 try:
#                     exit_dt = date.fromisoformat(exit_date)
#                     if exit_dt > date.today():
#                         return self._response(
#                             "Exit date cannot be in the future.\n\n"
#                             "Please enter a valid date:",
#                             "collect_block2"
#                         )
#                     value = exit_date
#                 except:
#                     return self._response(
#                         "Invalid date. Please use YYYY-MM-DD format:",
#                         "collect_block2"
#                     )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(date_of_exit_from_previous_company=value)
#             )

#             # Block 2 COMPLETE → Move to Bank Details
#             state.pop("block2_field", None)
#             await crud.update_session_state(self.db, session.session_id, state)

#             await crud.update_session_step(self.db, session.session_id, "collect_bank")

#             return self._response(
#                 "Personal details completed successfully.\n\n"
#                 "Now let's collect your bank information.\n\n"
#                 "Please enter your Bank Account Number:",
#                 "collect_bank"
#             )

#         return self._response("Please continue with the current field.", "collect_block2")
    
#         # =====================================================================
#     # STEP 5: COLLECT BANK DETAILS (PROFESSIONAL HDFC MESSAGE)
#     # =====================================================================

#     async def _step_collect_bank(self, session, message) -> Dict[str, Any]:
#         """
#         Collect bank details with professional HDFC preference message
#         """
#         state = session.state or {}
#         current_field = state.get("bank_field", "bank_acc_no")

#         # ----------------------------------------
#         # BANK ACCOUNT NUMBER
#         # ----------------------------------------
#         if current_field == "bank_acc_no":
#             # Handle "NONE" case for no bank account
#             if message.upper().strip() in ["NONE", "NO", "NOT AVAILABLE"]:
#                 # Store empty but valid bank details
#                 await crud.upsert_personal_details(
#                     self.db,
#                     session.candidate_id,
#                     PersonalDetailsUpdate(bank_acc_no="NOT_AVAILABLE", ifsc_code="NOT_AVAILABLE")
#                 )
                
#                 # Skip to nominees
#                 state.pop("bank_field", None)
#                 await crud.update_session_state(self.db, session.session_id, state)
#                 await crud.update_session_step(self.db, session.session_id, "nominee_intro")
                
#                 candidate = await crud.get_candidate(self.db, session.candidate_id)
#                 return self._response(
#                     f"Noted. We'll help you create an HDFC bank account on Day 1.\n\n"
#                     f"Now {candidate.first_name}, we need your nominee details for insurance.\n\n"
#                     "You can add 1 to 3 nominees. Total proportion must equal 100%.\n\n"
#                     "How many nominees would you like to add? (1-3)",
#                     "nominee_intro"
#                 )

#             clean = message.replace(' ', '').replace('-', '')
            
#             if not clean.isdigit() or len(clean) < 9 or len(clean) > 18:
#                 return self._response(
#                     "Bank Account Number must be 9-18 digits.\n"
#                     "Or type 'NONE' if you don't have a bank account.\n\n"
#                     "Please enter your Bank Account Number:",
#                     "collect_bank"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(bank_acc_no=clean)
#             )

#             state["bank_field"] = "ifsc"
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 "Bank Account Number saved.\n\n"
#                 "Please enter your IFSC Code:\n"
#                 "(11 characters, example: SBIN0001234)",
#                 "collect_bank"
#             )

#         # ----------------------------------------
#         # IFSC CODE
#         # ----------------------------------------
#         if current_field == "ifsc":
#             code = message.strip().upper()

#             if not self._val_ifsc(code):
#                 return self._response(
#                     "IFSC Code must be exactly 11 characters.\n"
#                     "Example: SBIN0001234\n\n"
#                     "Please enter your IFSC Code:",
#                     "collect_bank"
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(ifsc_code=code)
#             )

#             # Bank details complete → Move to Nominees
#             state.pop("bank_field", None)
#             await crud.update_session_state(self.db, session.session_id, state)

#             await crud.update_session_step(self.db, session.session_id, "nominee_intro")

#             candidate = await crud.get_candidate(self.db, session.candidate_id)

#             return self._response(
#                 f"Bank details saved successfully.\n\n"
#                 f"Now {candidate.first_name}, we need your nominee details for insurance.\n\n"
#                 "You can add 1 to 3 nominees. Total proportion must equal 100%.\n\n"
#                 "How many nominees would you like to add? (1-3)",
#                 "nominee_intro"
#             )

#         return self._response("Please continue with bank details.", "collect_bank")
    
#         # =====================================================================
#     # STEP 6: NOMINEE INTRO (PROFESSIONAL)
#     # =====================================================================

#     async def _step_nominee_intro(self, session, message) -> Dict[str, Any]:
#         """
#         Ask how many nominees (1-3) - Professional tone
#         """
#         try:
#             count = int(message.strip())
#             if count < 1 or count > 3:
#                 raise ValueError
#         except:
#             return self._response(
#                 "Please enter a valid number between 1 and 3:",
#                 "nominee_intro"
#             )

#         # Initialize nominee collection state
#         state = {
#             "nominee_count": count,
#             "current_nominee": 0,
#             "nominees": []
#         }
#         await crud.update_session_state(self.db, session.session_id, state)

#         await crud.update_session_step(self.db, session.session_id, "collect_nominee")

#         return self._response(
#             f"Let's add nominee 1 of {count}.\n\n"
#             "Please enter Nominee's Full Name:",
#             "collect_nominee"
#         )

#     # =====================================================================
#     # STEP 7: COLLECT NOMINEE DETAILS (PROFESSIONAL) - FIXED
#     # =====================================================================

#     async def _step_collect_nominee(self, session, message) -> Dict[str, Any]:
#         """
#         Collect nominee details - Professional tone
#         FIXED: Proper error handling and proportion validation
#         """
#         state = session.state or {}
#         idx = state.get("current_nominee", 0)
#         count = state.get("nominee_count", 1)
#         nominees = state.get("nominees", [])

#         # Check if we need to handle proportion corrections
#         if nominees and len(nominees) == count:
#             total_pct = sum(float(n.get("proportion", 0)) for n in nominees)
#             if abs(total_pct - 100.0) > 0.01:
#                 return await self._handle_nominee_proportion_correction(session, message)

#         # Ensure current nominee dict exists
#         if idx >= len(nominees):
#             nominees.append({})
        
#         current = nominees[idx]

#         # ----------------------------------------
#         # 1. NAME
#         # ----------------------------------------
#         if "name" not in current:
#             name = message.strip()
#             if not name or len(name) < 2:
#                 return self._response(
#                     "Please enter a valid name (at least 2 characters):",
#                     "collect_nominee"
#                 )

#             current["name"] = name
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"What is {name}'s relationship with you?\n\n"
#                 "Allowed: Father, Mother, Spouse, Child1, Child2, Sibling, Other",
#                 "collect_nominee"
#             )

#         # ----------------------------------------
#         # 2. RELATIONSHIP
#         # ----------------------------------------
#         if "relationship" not in current:
#             rel = message.strip()
#             if not rel:
#                 return self._response(
#                     "Please enter a valid relationship:",
#                     "collect_nominee"
#                 )

#             current["relationship"] = rel
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"Enter {current['name']}'s Date of Birth (YYYY-MM-DD):\n"
#                 "(Or type 'N/A' if unknown)",
#                 "collect_nominee"
#             )

#         # ----------------------------------------
#         # 3. DOB
#         # ----------------------------------------
#         if "dob" not in current:
#             dob = message.strip()
            
#             if dob.upper() in ["N/A", "NA"]:
#                 value = None
#             else:
#                 if not self._val_date(dob):
#                     return self._response(
#                         "Date must be YYYY-MM-DD format or 'N/A'.\n\n"
#                         "Please enter Date of Birth:",
#                         "collect_nominee"
#                     )
                
#                 try:
#                     dob_date = date.fromisoformat(dob)
#                     if dob_date > date.today():
#                         return self._response(
#                             "Date of birth cannot be in the future.\n\n"
#                             "Please enter a valid date:",
#                             "collect_nominee"
#                         )
#                     value = dob
#                 except:
#                     return self._response(
#                         "Invalid date format. Use YYYY-MM-DD:",
#                         "collect_nominee"
#                     )

#             current["dob"] = value
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"Enter {current['name']}'s Age:\n"
#                 "(Or type 'N/A' if unknown)",
#                 "collect_nominee"
#             )

#         # ----------------------------------------
#         # 4. AGE
#         # ----------------------------------------
#         if "age" not in current:
#             age_str = message.strip()
            
#             if age_str.upper() in ["N/A", "NA"]:
#                 value = None
#             else:
#                 try:
#                     age = int(age_str)
#                     if age <= 0 or age > 120:
#                         raise ValueError
#                     value = age
#                 except:
#                     return self._response(
#                         "Age must be between 1 and 120, or 'N/A'.\n\n"
#                         "Please enter age:",
#                         "collect_nominee"
#                     )

#             current["age"] = value
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"What percentage should {current['name']} receive?\n"
#                 "(Enter number only, e.g., 50 for 50%)",
#                 "collect_nominee"
#             )

#         # ----------------------------------------
#         # 5. PROPORTION
#         # ----------------------------------------
#         if "proportion" not in current:
#             try:
#                 pct = float(message.strip())
#                 if pct <= 0 or pct > 100:
#                     raise ValueError
#             except:
#                 return self._response(
#                     "Percentage must be between 0.01 and 100.\n\n"
#                     "Please enter percentage:",
#                     "collect_nominee"
#                 )

#             current["proportion"] = pct
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"Enter {current['name']}'s full address:\n"
#                 "(Must end with 6-digit PIN code)\n\n"
#                 "You can type multiple lines. Send when complete.",
#                 "collect_nominee"
#             )

#         # ----------------------------------------
#         # 6. ADDRESS
#         # ----------------------------------------
#         if "address" not in current:
#             address = message.strip()
            
#             if not self._val_address(address):
#                 return self._response(
#                     "Address must end with a 6-digit PIN code.\n"
#                     "Example: ... Chennai, Tamil Nadu 600001\n\n"
#                     "Please enter the address:",
#                     "collect_nominee"
#                 )

#             current["address"] = address
#             nominees[idx] = current
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)

#             # Check if more nominees needed
#             if idx < count - 1:
#                 # Move to next nominee
#                 state["current_nominee"] = idx + 1
#                 await crud.update_session_state(self.db, session.session_id, state)

#                 return self._response(
#                     f"Nominee {idx + 1} added successfully.\n\n"
#                     f"Let's add nominee {idx + 2} of {count}.\n\n"
#                     "Please enter Nominee's Full Name:",
#                     "collect_nominee"
#                 )
#             else:
#                 # All nominees collected → Validate and save
#                 return await self._finalize_nominees(session)

#         return self._response("Please continue with current nominee details.", "collect_nominee")

#     # =====================================================================
#     # NOMINEE PROPORTION CORRECTION HANDLER - FIXED
#     # =====================================================================

#     async def _handle_nominee_proportion_correction(self, session, message) -> Dict[str, Any]:
#         """
#         Handle nominee proportion corrections when total != 100%
#         FIXED: Proper parsing and validation
#         """
#         state = session.state or {}
#         nominees = state.get("nominees", [])
        
#         # Try to parse comma-separated percentages
#         try:
#             percentages = [p.strip() for p in message.split(',')]
#             new_percentages = []
            
#             for pct in percentages:
#                 if pct:
#                     value = float(pct)
#                     if value <= 0 or value > 100:
#                         raise ValueError("Percentage out of range")
#                     new_percentages.append(value)
            
#             # Check if we have the right number of percentages
#             if len(new_percentages) != len(nominees):
#                 return self._response(
#                     f"Please provide {len(nominees)} percentages separated by commas.\n\n"
#                     f"Example for {len(nominees)} nominees: {', '.join(['50'] * len(nominees))}",
#                     "collect_nominee"
#                 )
            
#             # Update proportions
#             total = 0
#             for i, pct in enumerate(new_percentages):
#                 nominees[i]["proportion"] = pct
#                 total += pct
            
#             state["nominees"] = nominees
#             await crud.update_session_state(self.db, session.session_id, state)
            
#             if abs(total - 100.0) <= 0.01:
#                 return await self._finalize_nominees(session)
#             else:
#                 return self._response(
#                     f"Updated proportions. Current total: {total}%\n\n"
#                     f"Still need to reach 100%. Please provide corrected percentages:",
#                     "collect_nominee"
#                 )
                
#         except ValueError:
#             # If comma parsing fails, try single number for last nominee
#             try:
#                 new_pct = float(message.strip())
#                 if 0 < new_pct <= 100:
#                     # Apply to last nominee
#                     nominees[-1]["proportion"] = new_pct
#                     state["nominees"] = nominees
#                     await crud.update_session_state(self.db, session.session_id, state)
                    
#                     total_pct = sum(float(n["proportion"]) for n in nominees)
                    
#                     if abs(total_pct - 100.0) <= 0.01:
#                         return await self._finalize_nominees(session)
#                     else:
#                         return self._response(
#                             f"Updated last nominee to {new_pct}%. Current total: {total_pct}%\n\n"
#                             f"Still need {100-total_pct}% to reach 100%. Please provide remaining percentage:",
#                             "collect_nominee"
#                         )
#             except ValueError:
#                 pass
            
#             return self._response(
#                 "I couldn't understand the percentages.\n\n"
#                 "Please provide percentages separated by commas.\n"
#                 f"Example for {len(nominees)} nominees: 60, 40",
#                 "collect_nominee"
#             )

#     # =====================================================================
#     # FINALIZE NOMINEES - FIXED
#     # =====================================================================

#     async def _finalize_nominees(self, session) -> Dict[str, Any]:
#         """
#         Validate nominee proportions and save to database
#         FIXED: Clear error messages and proper validation
#         """
#         state = session.state or {}
#         nominees = state.get("nominees", [])
#         nominee_count = state.get("nominee_count", 1)

#         # Validate total proportion = 100%
#         total_pct = sum(float(n["proportion"]) for n in nominees)

#         if abs(total_pct - 100.0) > 0.01:
#             # Build helpful message with current proportions
#             proportion_info = []
#             for i, n in enumerate(nominees, 1):
#                 proportion_info.append(f"Nominee {i}: {n['proportion']}%")
            
#             return self._response(
#                 f"Total proportion must equal 100%\n\n"
#                 f"Your current allocation:\n" + "\n".join(proportion_info) + f"\n\nTotal: {total_pct}%\n\n"
#                 "Please provide corrected percentages for each nominee:\n"
#                 "Format: 60, 40 (for 2 nominees)\n"
#                 "Example: 50, 30, 20 (for 3 nominees)\n\n"
#                 f"Enter new percentages separated by commas:",
#                 "collect_nominee"
#             )

#         # If proportions are correct, save and continue
#         await crud.delete_nominees(self.db, session.candidate_id)

#         for n in nominees:
#             nominee_obj = NomineeCreate(
#                 name=n["name"],
#                 relationship=n["relationship"],
#                 dob=n.get("dob"),
#                 age=n.get("age"),
#                 proportion=n["proportion"],
#                 address=n["address"]
#             )
#             await crud.create_nominee(self.db, session.candidate_id, nominee_obj)

#         candidate = await crud.get_candidate(self.db, session.candidate_id)
#         await crud.update_session_step(self.db, session.session_id, "dependent_intro")

#         return self._response(
#             f"Nominees saved successfully.\n\n"
#             f"Now {candidate.first_name}, let's add your dependents for insurance coverage.\n\n"
#             "Rules:\n"
#             "• You can add 0 to 5 dependents\n"
#             "• Only 1 spouse allowed\n"
#             "• Either (Father + Mother) OR (Father-in-law + Mother-in-law)\n"
#             "• Up to 2 children\n"
#             "• You are automatically included as 'Self'\n\n"
#             "How many dependents would you like to add? (0-5)",
#             "dependent_intro"
#         )
    

#         # =====================================================================
#     # STEP 8: DEPENDENT INTRO (PROFESSIONAL)
#     # =====================================================================

#     async def _step_dependent_intro(self, session, message) -> Dict[str, Any]:
#         """
#         Ask how many dependents (0-5) - Professional tone
#         """
#         try:
#             count = int(message.strip())
#             if count < 0 or count > 5:
#                 raise ValueError
#         except:
#             return self._response(
#                 "Please enter a valid number between 0 and 5:",
#                 "dependent_intro"
#             )

#         if count == 0:
#             # No dependents → Move to final confirmation
#             return await self._show_final_summary(session)

#         # Initialize dependent collection state
#         state = {
#             "dependent_count": count,
#             "current_dep": 0,
#             "dependents": []
#         }
#         await crud.update_session_state(self.db, session.session_id, state)

#         await crud.update_session_step(self.db, session.session_id, "collect_dependent")

#         return self._response(
#             f"Let's add dependent 1 of {count}.\n\n"
#             "Please enter Dependent's Full Name:",
#             "collect_dependent"
#         )

#     # =====================================================================
#     # STEP 9: COLLECT DEPENDENT DETAILS (PROFESSIONAL)
#     # =====================================================================

#     async def _step_collect_dependent(self, session, message) -> Dict[str, Any]:
#         """
#         Collect dependent details - Professional tone
#         """
#         state = session.state or {}
#         idx = state.get("current_dep", 0)
#         count = state.get("dependent_count", 1)
#         dependents = state.get("dependents", [])

#         # Ensure current dependent dict exists
#         if idx >= len(dependents):
#             dependents.append({})
        
#         current = dependents[idx]

#         # ----------------------------------------
#         # 1. NAME
#         # ----------------------------------------
#         if "name" not in current:
#             name = message.strip()
#             if not name or len(name) < 2:
#                 return self._response(
#                     "Please enter a valid name (at least 2 characters):",
#                     "collect_dependent"
#                 )

#             current["name"] = name
#             dependents[idx] = current
#             state["dependents"] = dependents
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"What is {name}'s relationship with you?\n\n"
#                 "Allowed: Spouse, Child1, Child2, Father, Mother, Father-in-law, Mother-in-law",
#                 "collect_dependent",
#                 quick=["Spouse", "Child1", "Child2", "Father", "Mother", "Father-in-law", "Mother-in-law"]
#             )

#         # ----------------------------------------
#         # 2. RELATIONSHIP (with validation)
#         # ----------------------------------------
#         if "relationship" not in current:
#             rel = message.strip()
#             rel_normalized = rel.lower().replace(' ', '-')

#             # Validate relationship is allowed
#             valid = ["spouse", "child1", "child2", "father", "mother", "father-in-law", "mother-in-law"]
#             if rel_normalized not in valid:
#                 return self._response(
#                     "Invalid relationship. Please choose from:\n"
#                     "Spouse, Child1, Child2, Father, Mother, Father-in-law, Mother-in-law",
#                     "collect_dependent",
#                     quick=["Spouse", "Child1", "Child2", "Father", "Mother", "Father-in-law", "Mother-in-law"]
#                 )

#             # Validate dependent rules
#             validation = await crud.validate_dependent_rules(
#                 self.db, session.candidate_id, rel_normalized
#             )

#             if not validation["valid"]:
#                 return self._response(
#                     f"{validation['error']}\n\n"
#                     "Please choose a different relationship:",
#                     "collect_dependent"
#                 )

#             current["relationship"] = rel
#             dependents[idx] = current
#             state["dependents"] = dependents
#             await crud.update_session_state(self.db, session.session_id, state)

#             return self._response(
#                 f"Enter {current['name']}'s Date of Birth (YYYY-MM-DD):\n"
#                 "(Or type 'N/A' if unknown)",
#                 "collect_dependent"
#             )

#         # ----------------------------------------
#         # 3. DOB
#         # ----------------------------------------
#         if "dob" not in current:
#             dob = message.strip()
            
#             if dob.upper() in ["N/A", "NA"]:
#                 value = None
#             else:
#                 if not self._val_date(dob):
#                     return self._response(
#                         "Date must be YYYY-MM-DD format or 'N/A'.\n\n"
#                         "Please enter Date of Birth:",
#                         "collect_dependent"
#                     )
                
#                 try:
#                     dob_date = date.fromisoformat(dob)
#                     if dob_date > date.today():
#                         return self._response(
#                             "Date of birth cannot be in the future.\n\n"
#                             "Please enter a valid date:",
#                             "collect_dependent"
#                         )
#                     value = dob
#                 except:
#                     return self._response(
#                         "Invalid date format. Use YYYY-MM-DD:",
#                         "collect_dependent"
#                     )

#             current["dob"] = value
#             dependents[idx] = current
#             state["dependents"] = dependents
#             await crud.update_session_state(self.db, session.session_id, state)

#             # Check if more dependents needed
#             if idx < count - 1:
#                 # Move to next dependent
#                 state["current_dep"] = idx + 1
#                 await crud.update_session_state(self.db, session.session_id, state)

#                 return self._response(
#                     f"Dependent {idx + 1} added successfully.\n\n"
#                     f"Let's add dependent {idx + 2} of {count}.\n\n"
#                     "Please enter Dependent's Full Name:",
#                     "collect_dependent"
#                 )
#             else:
#                 # All dependents collected → Save and show summary
#                 return await self._finalize_dependents(session)

#         return self._response("Please continue with current dependent details.", "collect_dependent")

#     # =====================================================================
#     # FINALIZE DEPENDENTS
#     # =====================================================================

#     async def _finalize_dependents(self, session) -> Dict[str, Any]:
#         """
#         Save dependents to database and show final summary
#         """
#         state = session.state or {}
#         dependents = state.get("dependents", [])

#         # Delete old dependents and insert new ones
#         await crud.delete_dependents(self.db, session.candidate_id)

#         for d in dependents:
#             dep_obj = DependentCreate(
#                 name=d["name"],
#                 relationship=d["relationship"],
#                 dob=d.get("dob")
#             )
#             await crud.create_dependent(self.db, session.candidate_id, dep_obj)

#         # Show final summary
#         return await self._show_final_summary(session)
    
#         # =====================================================================
#     # STEP 10: FINAL CONFIRMATION (PROFESSIONAL)
#     # =====================================================================

#     async def _show_final_summary(self, session) -> Dict[str, Any]:
#         """
#         Display complete onboarding summary for final confirmation
#         Professional tone, no emojis
#         """
#         # Get all data
#         personal = await crud.get_personal_details(self.db, session.candidate_id)
#         nominees = await crud.get_nominees(self.db, session.candidate_id)
#         dependents = await crud.get_dependents(self.db, session.candidate_id)

#         # Build summary
#         summary_lines = [
#             "FINAL CONFIRMATION",
#             "=" * 50,
#             "",
#             "PERSONAL DETAILS",
#             f"Full Name: {personal.full_name_as_per_aadhar}",
#             f"Date of Birth: {personal.dob}",
#             f"Gender: {personal.gender}",
#             f"Aadhar: {personal.aadhar_no}",
#             f"PAN: {personal.pan_no}",
#             f"Father/Husband: {personal.father_or_husband_name}",
#             f"Marital Status: {personal.marital_status}",
#             f"Blood Group: {personal.blood_group}",
#             f"Emergency Contact: {personal.emergency_contact_no}",
#             f"T-Shirt Size: {personal.t_shirt_size}",
#             f"Permanent Address: {personal.address_permanent}",
#             f"Current Address: {personal.address_current}",
#             f"PF Account: {personal.pf_acc_no or 'N/A'}",
#             f"UAN: {personal.uan or 'N/A'}",
#             f"Previous Exit Date: {personal.date_of_exit_from_previous_company or 'N/A'}",
#             "",
#             "BANK DETAILS",
#             f"Account Number: {personal.bank_acc_no}",
#             f"IFSC Code: {personal.ifsc_code}",
#             ""
#         ]

#         # Nominees
#         summary_lines.append("NOMINEES")
#         if nominees:
#             for i, n in enumerate(nominees, 1):
#                 summary_lines.append(
#                     f"{i}. {n.name} ({n.relationship_type}) - {n.proportion}% | "
#                     f"DOB: {n.dob or 'N/A'} | Age: {n.age or 'N/A'}"
#                 )
#         else:
#             summary_lines.append("No nominees added")
        
#         summary_lines.append("")

#         # Dependents
#         summary_lines.append("DEPENDENTS")
#         if dependents:
#             for i, d in enumerate(dependents, 1):
#                 summary_lines.append(
#                     f"{i}. {d.name} ({d.relationship_type}) | DOB: {d.dob or 'N/A'}"
#                 )
#         else:
#             summary_lines.append("No dependents added")

#         summary_lines.extend([
#             "",
#             "=" * 50,
#             "",
#             "Is all the information correct?"
#         ])

#         await crud.update_session_step(self.db, session.session_id, "final_confirmation")

#         return self._response(
#             "\n".join(summary_lines),
#             "final_confirmation",
#             quick=["Yes, Submit", "No, Need Changes"]
#         )

#     async def _step_final_confirmation(self, session, message) -> Dict[str, Any]:
#         """
#         Handle final confirmation or edits
#         Professional tone
#         """
#         msg = message.lower().strip()

#         if msg in ["yes", "y", "submit", "yes, submit", "correct"]:
#             # Mark session as completed
#             await crud.complete_session(self.db, session.session_id)

#             candidate = await crud.get_candidate(self.db, session.candidate_id)

#             return self._response(
#                 f"Congratulations {candidate.first_name}.\n\n"
#                 "Your onboarding has been completed successfully.\n\n"
#                 "All your details have been securely saved.\n\n"
#                 "Next Steps:\n"
#                 "• HR team will review your information\n"
#                 "• You will receive further instructions via email\n"
#                 "• Welcome to SEDIN Technologies\n\n"
#                 "You may now close this chat.",
#                 "completed"
#             )

#         # User wants to make changes
#         return self._response(
#             "Which section would you like to edit?\n\n"
#             "Options:\n"
#             "• Personal Details\n"
#             "• Bank Information\n"
#             "• Nominees\n"
#             "• Dependents\n\n"
#             "Please specify which section:",
#             "final_confirmation"
#         )

#     # =====================================================================
#     # STEP 11: COMPLETED
#     # =====================================================================

#     async def _step_completed(self, session, message) -> Dict[str, Any]:
#         """
#         Session already completed
#         """
#         return self._response(
#             "This onboarding session has already been completed.\n\n"
#             "If you need to make changes, please contact HR at hr@sedin.com",
#             "completed"
#         )

#     # =====================================================================
#     # STEP: UNKNOWN
#     # =====================================================================

#     async def _step_unknown(self, session, message) -> Dict[str, Any]:
#         """
#         Unknown step - restart from precheck
#         """
#         logger.warning(f"Unknown step: {session.current_step}")
#         await crud.update_session_step(self.db, session.session_id, "precheck")
        
#         return self._response(
#             "Something went wrong. Let's restart from the beginning.",
#             "precheck"
#         )

#     # =====================================================================
#     # PARSING HELPERS
#     # =====================================================================

#     def _parse_field_updates(self, message: str) -> Dict[str, Any]:
#         """
#         Parse field correction messages like:
#         "dob: 1995-01-15, gender: Male, pan: ABCDE1234F"
        
#         Returns dict with DB field names as keys
#         """
#         updates = {}
        
#         # Split by commas but preserve colons
#         parts = [p.strip() for p in re.split(r',\s*(?=[^,]+:)', message) if p.strip()]
        
#         # Field name mapping (user input → DB field)
#         field_mapping = {
#             'dob': 'dob',
#             'date of birth': 'dob',
#             'birth date': 'dob',
#             'dateofbirth': 'dob',
            
#             'gender': 'gender',
#             'sex': 'gender',
            
#             'aadhar': 'aadhar_no',
#             'aadhar_no': 'aadhar_no',
#             'aadhar number': 'aadhar_no',
#             'aadharnumber': 'aadhar_no',
            
#             'pan': 'pan_no',
#             'pan_no': 'pan_no',
#             'pan number': 'pan_no',
#             'pannumber': 'pan_no',
#         }
        
#         for part in parts:
#             if ':' not in part:
#                 continue
            
#             key, value = part.split(':', 1)
#             key = key.strip().lower().replace(' ', '').replace('_', '')
#             value = value.strip()
            
#             # Find matching DB field
#             for user_key, db_key in field_mapping.items():
#                 if key == user_key.replace(' ', '').replace('-', '').replace('_', ''):
#                     updates[db_key] = value
#                     break
        
#         return updates

#     # =====================================================================
#     # STRUCTURED MESSAGE HANDLERS
#     # =====================================================================

#     async def _handle_structured_personal_update(
#         self, 
#         session, 
#         message_data: Dict
#     ) -> Dict[str, Any]:
#         """Handle bulk personal details update from frontend"""
#         try:
#             pd = message_data.get("personal_details", {})
#             if not pd:
#                 return self._response(
#                     "No personal details provided.",
#                     session.current_step
#                 )

#             # Build update object with only provided fields
#             update_kwargs = {}
#             allowed_fields = [
#                 "full_name_as_per_aadhar", "dob", "gender", "aadhar_no", "pan_no",
#                 "father_or_husband_name", "marital_status", "blood_group",
#                 "emergency_contact_no", "t_shirt_size",
#                 "address_permanent", "address_current",
#                 "pf_acc_no", "uan", "date_of_exit_from_previous_company",
#                 "bank_acc_no", "ifsc_code"
#             ]

#             for field in allowed_fields:
#                 if field in pd and pd[field]:
#                     val = pd[field]
#                     update_kwargs[field] = None if str(val).upper() == "N/A" else val

#             # Apply update
#             update_obj = PersonalDetailsUpdate(**update_kwargs)
#             await crud.upsert_personal_details(
#                 self.db, 
#                 session.candidate_id, 
#                 update_obj
#             )

#             await crud.save_chatbot_message(
#                 self.db,
#                 session.session_id,
#                 "bot",
#                 "Personal details updated successfully."
#             )

#             # Decide next step
#             personal = await crud.get_personal_details(self.db, session.candidate_id)
            
#             if not personal.bank_acc_no or not personal.ifsc_code:
#                 await crud.update_session_step(self.db, session.session_id, "collect_bank")
#                 return self._response(
#                     "Personal details saved.\n\nPlease provide your Bank Account Number:",
#                     "collect_bank"
#                 )

#             await crud.update_session_step(self.db, session.session_id, "nominee_intro")
#             return self._response(
#                 "Personal details saved.\n\nHow many nominees would you like to add? (1-3)",
#                 "nominee_intro"
#             )

#         except Exception as e:
#             logger.exception("Structured personal update failed")
#             return self._response(
#                 "Failed to update personal details. Please try again.",
#                 session.current_step
#             )

#     async def _handle_structured_bank_update(
#         self, 
#         session, 
#         message_data: Dict
#     ) -> Dict[str, Any]:
#         """Handle bank details update from frontend"""
#         try:
#             bd = message_data.get("bank_details", {})
#             if not bd or "bank_acc_no" not in bd or "ifsc_code" not in bd:
#                 return self._response(
#                     "Bank account and IFSC code are required.",
#                     session.current_step
#                 )

#             await crud.upsert_personal_details(
#                 self.db,
#                 session.candidate_id,
#                 PersonalDetailsUpdate(
#                     bank_acc_no=bd["bank_acc_no"],
#                     ifsc_code=bd["ifsc_code"]
#                 )
#             )

#             await crud.update_session_step(self.db, session.session_id, "nominee_intro")
#             return self._response(
#                 "Bank details saved.\n\nHow many nominees would you like to add? (1-3)",
#                 "nominee_intro"
#             )

#         except Exception as e:
#             logger.exception("Structured bank update failed")
#             return self._response(
#                 "Failed to update bank details. Please try again.",
#                 session.current_step
#             )
#     async def _handle_structured_dependents_update(
#         self,
#         session,
#         message_data: Dict
#     ) -> Dict[str, Any]:
#         """
#         Handle bulk dependents update from frontend
#         Professional tone
#         """
#         try:
#             dependents_list = message_data.get("dependents", [])
#             if dependents_list is None:
#                 return self._response(
#                     "No dependents provided.",
#                     session.current_step
#                 )

#             # If user provided 0 dependents → skip to final summary
#             if isinstance(dependents_list, list) and len(dependents_list) == 0:
#                 await crud.delete_dependents(self.db, session.candidate_id)
#                 return await self._show_final_summary(session)

#             # Validate and save dependents
#             validated_dependents = []

#             for dep in dependents_list:
#                 name = dep.get("name")
#                 relationship = dep.get("relationship")
#                 dob = dep.get("dob")

#                 # Basic name validation
#                 if not name or len(name.strip()) < 2:
#                     return self._response(
#                         "Each dependent must have a valid name.",
#                         session.current_step
#                     )

#                 if not relationship:
#                     return self._response(
#                         f"Dependent '{name}' is missing relationship information.",
#                         session.current_step
#                     )

#                 relationship_norm = relationship.lower().replace(" ", "-")

#                 # Validate relationship with business rules
#                 validation = await crud.validate_dependent_rules(
#                     self.db,
#                     session.candidate_id,
#                     relationship_norm
#                 )

#                 if not validation["valid"]:
#                     return self._response(
#                         f"{validation['error']}\n\n"
#                         "Please correct dependent relationships and try again.",
#                         session.current_step
#                     )

#                 # Validate DOB if present
#                 if dob and dob.upper() not in ["N/A", "NA"]:
#                     if not self._val_date(dob):
#                         return self._response(
#                             f"The date of birth for dependent '{name}' must be in YYYY-MM-DD format.",
#                             session.current_step
#                         )

#                 validated_dependents.append({
#                     "name": name.strip(),
#                     "relationship": relationship.strip(),
#                     "dob": None if not dob or dob.upper() in ["N/A", "NA"] else dob.strip()
#                 })

#             # Clear existing dependents
#             await crud.delete_dependents(self.db, session.candidate_id)

#             # Insert new validated dependents
#             for d in validated_dependents:
#                 dep_obj = DependentCreate(
#                     name=d["name"],
#                     relationship=d["relationship"],
#                     dob=d["dob"]
#                 )
#                 await crud.create_dependent(self.db, session.candidate_id, dep_obj)

#             # When dependents are updated → move directly to final summary
#             await crud.update_session_step(self.db, session.session_id, "final_confirmation")

#             return await self._show_final_summary(session)

#         except Exception as e:
#             logger.exception("Structured dependents update failed")
#             return self._response(
#                 "Failed to update dependent details. Please try again.",
#                 session.current_step
#             )




"""
PROFESSIONAL HR ONBOARDING CHATBOT FLOW
Corporate professional tone - No emojis
Smart resume logic with completion status
Full editing system (Personal / Bank / Nominee / Dependent)
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from chatbot.db import crud
from chatbot.schemas.chatbot import (
    ChatMessage,
    PersonalDetailsUpdate,
    NomineeCreate,
    DependentCreate
)

logger = logging.getLogger(__name__)


# ============================================================
# NORMALIZATION MAPS (for edit flows)
# ============================================================

PERSONAL_FIELD_MAP = {
    # core
    "fullname": "full_name_as_per_aadhar",
    "full-name": "full_name_as_per_aadhar",
    "full_name_as_per_aadhar": "full_name_as_per_aadhar",

    "dob": "dob",
    "dateofbirth": "dob",

    "gender": "gender",

    "aadhar": "aadhar_no",
    "aadharno": "aadhar_no",
    "aadhar_no": "aadhar_no",

    "pan": "pan_no",
    "panno": "pan_no",
    "pan_no": "pan_no",

    # extended
    "father_or_husband_name": "father_or_husband_name",
    "fatherorhusbandname": "father_or_husband_name",

    "maritalstatus": "marital_status",
    "marital_status": "marital_status",

    "bloodgroup": "blood_group",
    "blood_group": "blood_group",

    "emergencycontactno": "emergency_contact_no",
    "emergency_contact_no": "emergency_contact_no",

    "tshirtsize": "t_shirt_size",
    "t_shirt_size": "t_shirt_size",

    "address_permanent": "address_permanent",
    "addresspermanent": "address_permanent",

    "address_current": "address_current",
    "addresscurrent": "address_current",

    "pfaccno": "pf_acc_no",
    "pf_acc_no": "pf_acc_no",

    "uan": "uan",

    "dateexit": "date_of_exit_from_previous_company",
    "date_of_exit_from_previous_company": "date_of_exit_from_previous_company",

    # bank as part of personal edit
    "bankaccno": "bank_acc_no",
    "bank_acc_no": "bank_acc_no",

    "ifsc": "ifsc_code",
    "ifsc_code": "ifsc_code",
}

NOMINEE_FIELD_MAP = {
    "name": "name",
    "relationship": "relationship",
    "dob": "dob",
    "age": "age",
    "proportion": "proportion",
    "address": "address"
}

DEPENDENT_FIELD_MAP = {
    "name": "name",
    "relationship": "relationship",
    "dob": "dob"
}


# ============================================================
# CHATBOT FLOW ENGINE
# ============================================================

class ChatbotFlow:
    """
    Professional chatbot flow engine
    Corporate tone, full edit support.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # ============================================================
    # MASTER ROUTER
    # ============================================================

    async def process_message(
        self,
        session,
        user_message: str,
        message_data: Dict = None
    ) -> Dict[str, Any]:

        logger.info(
            f"[FLOW] Session {session.session_id} | Step={session.current_step} "
            f"| UserMessage='{user_message}'"
        )

        await crud.save_chatbot_message(
            self.db, session.session_id, "user", user_message
        )

        # ------------------------------------------------------
        # Structured (JSON) messages
        # ------------------------------------------------------
        if message_data:
            try:
                msg_type = message_data.get("message")
                if msg_type == "update_personal_details":
                    return await self._handle_structured_personal_update(session, message_data)
                elif msg_type == "update_bank_details":
                    return await self._handle_structured_bank_update(session, message_data)
                elif msg_type == "update_nominees":
                    return await self._handle_structured_nominees_update(session, message_data)
                elif msg_type == "update_dependents":
                    return await self._handle_structured_dependents_update(session, message_data)
            except Exception:
                logger.exception("Structured update failed.")
                return self._response(
                    "Error processing your update. Please try again.",
                    session.current_step
                )

        # ------------------------------------------------------
        # Handler Routing
        # ------------------------------------------------------
        handlers = {
            # MAIN FLOW
            "precheck": self._step_precheck,
            "collect_fullname": self._step_collect_fullname,
            "collect_block1": self._step_collect_block1,
            "confirm_block1": self._step_confirm_block1,
            "collect_block2": self._step_collect_block2,
            "collect_bank": self._step_collect_bank,
            "nominee_intro": self._step_nominee_intro,
            "collect_nominee": self._step_collect_nominee,
            "dependent_intro": self._step_dependent_intro,
            "collect_dependent": self._step_collect_dependent,
            "final_confirmation": self._step_final_confirmation,
            "resume_summary": self._step_resume_summary,
            "completed": self._step_completed,

            # REQUIRED FOR NEW EDIT SYSTEM
            "edit_section_intro": self._step_edit_section_intro,
            "edit_select": self._step_edit_select,

            # PERSONAL EDIT
            "edit_personal_show": self._edit_personal_show,
            "edit_personal_update": self._step_edit_personal_update,

            # BANK EDIT
            "edit_bank_show": self._edit_bank_show,
            "edit_bank_update": self._step_edit_bank_update,

            # NOMINEE EDIT
            "edit_nominee_list": self._edit_nominee_list,
            "edit_nominee_select": self._step_edit_nominee_select,
            "edit_nominee_update": self._step_edit_nominee_update,

            # DEPENDENT EDIT
            "edit_dependent_list": self._edit_dependent_list,
            "edit_dependent_select": self._step_edit_dependent_select,
            "edit_dependent_update": self._step_edit_dependent_update,

            # FALLBACK
            "unknown": self._step_unknown,
        }


        handler = handlers.get(session.current_step, self._step_unknown)

        try:
            return await handler(session, user_message)
        except Exception:
            logger.exception(f"Error in step {session.current_step}")
            return self._response(
                "I did not understand that. Please try again.",
                session.current_step
            )

    # ============================================================
    # BASIC RESPONSE WRAPPER
    # ============================================================

    def _response(
        self,
        text: str,
        next_step: str,
        quick: Optional[List[str]] = None,
        message_type: str = "text"
    ):
        return {
            "messages": [
                ChatMessage(
                    sender="bot",
                    type=message_type,
                    text=text,
                    quickReplies=quick or []
                )
            ],
            "next_step": next_step
        }

    # ============================================================
    # VALIDATORS
    # ============================================================

    def _val_date(self, s: str) -> bool:
        return bool(re.match(r'^\d{4}-\d{2}-\d{2}$', s))

    def _val_pan(self, pan: str) -> bool:
        return bool(re.match(r'^[A-Z]{5}\d{4}[A-Z]$', pan.upper()))

    def _val_aadhar(self, a: str) -> bool:
        a = a.replace(" ", "").replace("-", "")
        return a.isdigit() and len(a) == 12

    def _val_ifsc(self, s: str) -> bool:
        return len(s) == 11

    def _val_address(self, s: str) -> bool:
        return bool(re.search(r"\b\d{6}\b$", s.strip()))

    # ============================================================
    # HELPER: Normal KV parsing for edits
    # ============================================================

    def _parse_kv(self, message: str) -> Dict[str, str]:
        """
        Parse "key: value, key2: value2" into dict
        """
        out = {}
        parts = [p.strip() for p in re.split(r',\s*(?=[^,]+:)', message) if p.strip()]
        for part in parts:
            if ":" not in part:
                continue
            k, v = part.split(":", 1)
            out[k.strip().lower().replace(" ", "").replace("_", "")] = v.strip()
        return out

    # ============================================================
    # STEP 0 — PRECHECK + SMART RESUME
    # ============================================================

    async def _step_precheck(self, session, message):
        candidate = await crud.get_candidate(self.db, session.candidate_id)
        if not candidate:
            return self._response(
                "Candidate not found. Please contact support.",
                "completed"
            )

        status = await crud.get_onboarding_completion_status(
            self.db, session.candidate_id
        )

        # Already completed
        if status["overall_complete"]:
            await crud.update_session_step(self.db, session.session_id, "completed")
            return self._response(
                f"Hello {candidate.first_name}. Your onboarding is already complete.\n"
                "For changes, please contact HR.",
                "completed"
            )

        # Check if basic data exists → show resume summary
        personal = await crud.get_personal_details(self.db, session.candidate_id)
        if personal:
            has_core = (
                personal.full_name_as_per_aadhar and
                personal.dob and
                personal.gender and
                personal.aadhar_no and
                personal.pan_no
            )

            if has_core:
                await crud.update_session_step(self.db, session.session_id, "resume_summary")
                return await self._show_resume_summary(session)

        # New user
        if not personal:
            await crud.init_personal_details(self.db, session.candidate_id)
            await crud.update_session_step(self.db, session.session_id, "collect_fullname")
            return self._response(
                f"Welcome to SEDIN Technologies onboarding {candidate.first_name}.\n\n"
                "Please enter your Full Name as per Aadhar:",
                "collect_fullname"
            )

        # Name missing
        if not personal.full_name_as_per_aadhar:
            await crud.update_session_step(self.db, session.session_id, "collect_fullname")
            return self._response(
                "Please enter your Full Name as per Aadhar:",
                "collect_fullname"
            )

        # Continue to Block1
        await crud.update_session_step(self.db, session.session_id, "collect_block1")
        return self._response(
            "Please enter your Date of Birth (YYYY-MM-DD):",
            "collect_block1"
        )

    # ============================================================
    # RESUME SUMMARY
    # ============================================================

    async def _show_resume_summary(self, session):
        candidate = await crud.get_candidate(self.db, session.candidate_id)
        personal = await crud.get_personal_details(self.db, session.candidate_id)
        nominees = await crud.get_nominees(self.db, session.candidate_id)
        dependents = await crud.get_dependents(self.db, session.candidate_id)
        status = await crud.get_onboarding_completion_status(self.db, session.candidate_id)

        lines = [
            f"Welcome back {candidate.first_name}.",
            "",
            "CURRENT DETAILS SUMMARY",
            "=" * 40,
            "",
            "PERSONAL INFORMATION",
            f"• Full Name: {personal.full_name_as_per_aadhar or 'Not provided'}",
            f"• DOB: {personal.dob or 'Not provided'}",
            f"• Gender: {personal.gender or 'Not provided'}",
            f"• Aadhar: {personal.aadhar_no or 'Not provided'}",
            f"• PAN: {personal.pan_no or 'Not provided'}",
            "",
            "BANK DETAILS",
            f"• Account Number: {personal.bank_acc_no or 'Not provided'}",
            f"• IFSC: {personal.ifsc_code or 'Not provided'}",
            "",
            f"NOMINEES: {len(nominees)}",
            f"DEPENDENTS: {len(dependents)}",
            "",
            "Are these details correct?"
        ]

        await crud.update_session_step(self.db, session.session_id, "resume_summary")

        return self._response(
            "\n".join(lines),
            "resume_summary",
            quick=["Confirm and Continue", "Edit Details"]
        )

    async def _step_resume_summary(self, session, message):
        msg = message.lower().strip()

        if msg in ["confirm", "yes", "correct", "continue", "confirm and continue"]:
            status = await crud.get_onboarding_completion_status(
                self.db, session.candidate_id
            )

            if not status["nominees_complete"]:
                await crud.update_session_step(self.db, session.session_id, "nominee_intro")
                return self._response(
                    "How many nominees would you like to add? (1-3)",
                    "nominee_intro"
                )

            if not status["dependents_complete"]:
                await crud.update_session_step(self.db, session.session_id, "dependent_intro")
                return self._response(
                    "How many dependents would you like to add? (0-5)",
                    "dependent_intro"
                )

            return await self._show_final_summary(session)

        if msg in ["edit", "change", "no"]:
            await crud.update_session_step(self.db, session.session_id, "edit_select")
            return self._response(
                "Which section would you like to edit?\n\n"
                "• Personal Details\n"
                "• Bank Information\n"
                "• Nominees\n"
                "• Dependents",
                "edit_select"
            )

        return await self._show_resume_summary(session)

    # ============================================================
    # STEP 1 — COLLECT FULL NAME
    # ============================================================

    async def _step_collect_fullname(self, session, message):
        name = message.strip()

        if len(name) < 2:
            return self._response(
                "Please enter a valid full name:",
                "collect_fullname"
            )

        await crud.upsert_personal_details(
            self.db,
            session.candidate_id,
            PersonalDetailsUpdate(full_name_as_per_aadhar=name)
        )

        await crud.update_session_step(self.db, session.session_id, "collect_block1")

        return self._response(
            "Thank you.\nPlease enter your Date of Birth (YYYY-MM-DD):",
            "collect_block1"
        )

    # ============================================================
    # STEP 2 — BLOCK1 (DOB → Gender → Aadhar → PAN)
    # ============================================================

    async def _step_collect_block1(self, session, message):
        state = session.state or {}
        field = state.get("block1", "dob")

        # -------------------- DOB ---------------------------
        if field == "dob":
            if not self._val_date(message):
                return self._response(
                    "Invalid date. Please enter in YYYY-MM-DD format:",
                    "collect_block1"
                )

            # Age validation
            dob = date.fromisoformat(message)
            age = (date.today() - dob).days // 365
            if age < 18 or age > 100:
                return self._response(
                    "Age must be between 18 and 100 years.\n"
                    "Please enter a valid DOB:",
                    "collect_block1"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(dob=message)
            )

            state["block1"] = "gender"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "DOB saved.\nPlease select your Gender:",
                "collect_block1",
                quick=["Male", "Female", "Other"]
            )

        # -------------------- GENDER ---------------------------
        if field == "gender":
            g = message.lower().strip()
            if g not in ["male", "female", "other"]:
                return self._response(
                    "Please select a valid gender:",
                    "collect_block1",
                    quick=["Male", "Female", "Other"]
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(gender=g.capitalize())
            )

            state["block1"] = "aadhar"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Gender saved.\nPlease enter your Aadhar Number (12 digits):",
                "collect_block1"
            )

        # -------------------- AADHAR ---------------------------
        if field == "aadhar":
            if not self._val_aadhar(message):
                return self._response(
                    "Aadhar must be exactly 12 digits.\n"
                    "Please enter again:",
                    "collect_block1"
                )

            clean = message.replace(" ", "").replace("-", "")

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(aadhar_no=clean)
            )

            state["block1"] = "pan"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Aadhar saved.\nPlease enter your PAN Number (ABCDE1234F):",
                "collect_block1"
            )

        # -------------------- PAN ---------------------------
        if field == "pan":
            if not self._val_pan(message):
                return self._response(
                    "Invalid PAN format.\nPlease enter PAN as ABCDE1234F:",
                    "collect_block1"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(pan_no=message.upper())
            )

            # Reset
            state.pop("block1", None)
            await crud.update_session_state(self.db, session.session_id, state)

            # Show summary
            personal = await crud.get_personal_details(self.db, session.candidate_id)
            summary = (
                "Core Personal Details:\n\n"
                f"DOB: {personal.dob}\n"
                f"Gender: {personal.gender}\n"
                f"Aadhar: {personal.aadhar_no}\n"
                f"PAN: {personal.pan_no}\n\n"
                "Are these details correct?"
            )

            await crud.update_session_step(self.db, session.session_id, "confirm_block1")

            return self._response(
                summary,
                "confirm_block1",
                quick=["Yes, Correct", "No, Need Correction"]
            )

        return self._response("Please continue.", "collect_block1")

    # ============================================================
    # STEP 3 — CONFIRM BLOCK1 (with corrections)
    # ============================================================

    async def _step_confirm_block1(self, session, message):
        msg = message.lower().strip()

        if msg in ["yes", "correct", "yes, correct"]:
            await crud.update_session_step(self.db, session.session_id, "collect_block2")
            return self._response(
                "Thank you.\nPlease enter your Father or Husband Name:",
                "collect_block2"
            )

        if msg in ["no", "need correction", "no, need correction"]:
            return self._response(
                "Please provide corrections in this format:\n"
                "dob: 1995-01-15, gender: Male, pan: ABCDE1234F",
                "confirm_block1"
            )

        # Try to parse corrections
        updates = self._parse_kv(message)
        if not updates:
            return self._response(
                "Unable to understand corrections.\n"
                "Use format: dob: 1995-01-15, gender: Male",
                "confirm_block1"
            )

        mapped = {}
        errors = []

        for k, v in updates.items():
            if k not in PERSONAL_FIELD_MAP:
                errors.append(f"Invalid field: {k}")
                continue

            field = PERSONAL_FIELD_MAP[k]

            # Field validations
            if field == "dob" and not self._val_date(v):
                errors.append("DOB must be YYYY-MM-DD")
            if field == "pan_no" and not self._val_pan(v):
                errors.append("PAN must be ABCDE1234F")
            if field == "aadhar_no" and not self._val_aadhar(v):
                errors.append("Aadhar must be 12 digits")

            mapped[field] = v

        if errors:
            return self._response(
                "Validation errors:\n" + "\n".join(f"• {e}" for e in errors),
                "confirm_block1"
            )

        await crud.upsert_personal_details(
            self.db, session.candidate_id, PersonalDetailsUpdate(**mapped)
        )

        # Show updated summary
        personal = await crud.get_personal_details(self.db, session.candidate_id)
        summary = (
            "Updated Details:\n\n"
            f"DOB: {personal.dob}\n"
            f"Gender: {personal.gender}\n"
            f"Aadhar: {personal.aadhar_no}\n"
            f"PAN: {personal.pan_no}\n\n"
            "Are these correct now?"
        )

        return self._response(
            summary,
            "confirm_block1",
            quick=["Yes, Correct", "No, Need Correction"]
        )

    # ============================================================
    # STEP 4 — BLOCK2 (EXTENDED PERSONAL DETAILS)
    # ============================================================

    async def _step_collect_block2(self, session, message):
        """
        Collect full extended personal details:
        father_or_husband_name → marital_status → blood_group → emergency_contact →
        t_shirt_size → permanent_address → current_address → pf → uan → exit_date
        """
        state = session.state or {}
        field = state.get("block2", "father_or_husband_name")

        # ----------------------------------------------------------
        # 1. FATHER / HUSBAND NAME
        # ----------------------------------------------------------
        if field == "father_or_husband_name":
            if len(message.strip()) < 2:
                return self._response(
                    "Please enter a valid name:",
                    "collect_block2"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(father_or_husband_name=message.strip())
            )

            state["block2"] = "marital_status"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Father/Husband Name saved.\nPlease select your Marital Status:",
                "collect_block2",
                quick=["Single", "Married", "Divorced", "Widowed", "Other"]
            )

        # ----------------------------------------------------------
        # 2. MARITAL STATUS
        # ----------------------------------------------------------
        if field == "marital_status":
            valid = ["single", "married", "divorced", "widowed", "other"]
            msg = message.lower().strip()

            if msg not in valid:
                return self._response(
                    "Please select a valid marital status:",
                    "collect_block2",
                    quick=["Single", "Married", "Divorced", "Widowed", "Other"]
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(marital_status=msg.capitalize())
            )

            state["block2"] = "blood_group"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Marital Status saved.\nPlease select your Blood Group:",
                "collect_block2",
                quick=["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
            )

        # ----------------------------------------------------------
        # 3. BLOOD GROUP
        # ----------------------------------------------------------
        if field == "blood_group":
            bg = message.upper().strip()
            valid = ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]

            if bg not in valid:
                return self._response(
                    "Please select a valid blood group:",
                    "collect_block2",
                    quick=valid
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(blood_group=bg)
            )

            state["block2"] = "emergency_contact_no"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Blood Group saved.\nPlease enter your Emergency Contact Number:",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 4. EMERGENCY CONTACT NO
        # ----------------------------------------------------------
        if field == "emergency_contact_no":
            clean = message.replace(" ", "").replace("-", "").replace("+", "")

            if not clean.isdigit() or not (10 <= len(clean) <= 15):
                return self._response(
                    "Emergency contact must be 10–15 digits.\nPlease re-enter:",
                    "collect_block2"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(emergency_contact_no=clean)
            )

            state["block2"] = "t_shirt_size"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Emergency Contact saved.\nSelect your T-shirt size:",
                "collect_block2",
                quick=["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
            )

        # ----------------------------------------------------------
        # 5. T-SHIRT SIZE
        # ----------------------------------------------------------
        if field == "t_shirt_size":
            size = message.upper().strip()
            valid = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]

            if size not in valid:
                return self._response(
                    "Please select a valid size:",
                    "collect_block2",
                    quick=valid
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(t_shirt_size=size)
            )

            state["block2"] = "address_permanent"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "T-shirt size saved.\nPlease enter your Permanent Address "
                "(must end with a 6-digit PIN):",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 6. PERMANENT ADDRESS
        # ----------------------------------------------------------
        if field == "address_permanent":
            if not self._val_address(message):
                return self._response(
                    "Address must end with a 6-digit PIN.\nPlease re-enter:",
                    "collect_block2"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(address_permanent=message.strip())
            )

            state["block2"] = "address_current"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Permanent Address saved.\n"
                "Enter Current Address (or type 'same' if same as permanent):",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 7. CURRENT ADDRESS
        # ----------------------------------------------------------
        if field == "address_current":
            personal = await crud.get_personal_details(self.db, session.candidate_id)

            if message.lower().strip() in ["same", "same as above", "same as permanent"]:
                addr = personal.address_permanent
            else:
                if not self._val_address(message):
                    return self._response(
                        "Address must end with a 6-digit PIN.\n"
                        "Or type 'same'.\nPlease enter again:",
                        "collect_block2"
                    )
                addr = message.strip()

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(address_current=addr)
            )

            state["block2"] = "pf_acc_no"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Current Address saved.\nEnter your PF Account Number (or 'N/A'):",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 8. PF ACCOUNT NUMBER
        # ----------------------------------------------------------
        if field == "pf_acc_no":
            pf = message.strip()
            val = None if pf.lower() in ["n/a", "na", "none"] else pf

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(pf_acc_no=val)
            )

            state["block2"] = "uan"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "PF saved.\nEnter your UAN (or 'N/A'):",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 9. UAN
        # ----------------------------------------------------------
        if field == "uan":
            uan = message.strip()
            val = None if uan.lower() in ["n/a", "na", "none"] else uan

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(uan=val)
            )

            state["block2"] = "exit_date"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "UAN saved.\nEnter exit date from previous company (YYYY-MM-DD) or 'N/A':",
                "collect_block2"
            )

        # ----------------------------------------------------------
        # 10. EXIT DATE
        # ----------------------------------------------------------
        if field == "exit_date":
            msg = message.strip()

            if msg.lower() in ["n/a", "na", "none"]:
                val = None
            else:
                if not self._val_date(msg):
                    return self._response(
                        "Invalid date. Use YYYY-MM-DD or 'N/A':",
                        "collect_block2"
                    )
                val = msg

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(date_of_exit_from_previous_company=val)
            )

            # DONE → Move to bank
            state.pop("block2", None)
            await crud.update_session_state(self.db, session.session_id, state)
            await crud.update_session_step(self.db, session.session_id, "collect_bank")

            return self._response(
                "Personal details saved.\nPlease enter your Bank Account Number:",
                "collect_bank"
            )

        return self._response("Please continue.", "collect_block2")

    # ============================================================
    # STEP 5 — BANK DETAILS
    # ============================================================

    async def _step_collect_bank(self, session, message):
        state = session.state or {}
        field = state.get("bank", "acc")

        # --------------------------- ACCOUNT NUMBER ------------------------
        if field == "acc":
            msg = message.strip()

            if msg.lower() in ["none", "no", "not available"]:
                await crud.upsert_personal_details(
                    self.db, session.candidate_id,
                    PersonalDetailsUpdate(
                        bank_acc_no="NOT_AVAILABLE",
                        ifsc_code="NOT_AVAILABLE"
                    )
                )

                # Skip → Nominee intro
                state.pop("bank", None)
                await crud.update_session_state(self.db, session.session_id, state)
                await crud.update_session_step(self.db, session.session_id, "nominee_intro")

                return self._response(
                    "Noted. We will assist you with HDFC account opening on Day 1.\n"
                    "How many nominees would you like to add? (1–3)",
                    "nominee_intro"
                )

            clean = msg.replace(" ", "").replace("-", "")

            if not clean.isdigit() or not (9 <= len(clean) <= 18):
                return self._response(
                    "Bank account must be 9–18 digits.\nRe-enter or type NONE:",
                    "collect_bank"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(bank_acc_no=clean)
            )

            state["bank"] = "ifsc"
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                "Account Number saved.\nEnter IFSC Code (11 characters):",
                "collect_bank"
            )

        # --------------------------- IFSC -------------------------------
        if field == "ifsc":
            code = message.strip().upper()

            if not self._val_ifsc(code):
                return self._response(
                    "IFSC must be exactly 11 characters.\nPlease re-enter:",
                    "collect_bank"
                )

            await crud.upsert_personal_details(
                self.db, session.candidate_id,
                PersonalDetailsUpdate(ifsc_code=code)
            )

            # Done → Nominee intro
            state.pop("bank", None)
            await crud.update_session_state(self.db, session.session_id, state)
            await crud.update_session_step(self.db, session.session_id, "nominee_intro")

            return self._response(
                "Bank details saved.\nHow many nominees would you like to add? (1–3)",
                "nominee_intro"
            )

        return self._response("Please continue.", "collect_bank")

    # ============================================================
    # STEP 6 — NOMINEE INTRO
    # ============================================================

    async def _step_nominee_intro(self, session, message):
        try:
            count = int(message.strip())
            if count < 1 or count > 3:
                raise ValueError
        except:
            return self._response(
                "Please enter a number between 1 and 3:",
                "nominee_intro"
            )

        state = {"nom_count": count, "idx": 0, "nominees": []}
        await crud.update_session_state(self.db, session.session_id, state)
        await crud.update_session_step(self.db, session.session_id, "collect_nominee")

        return self._response(
            f"Adding Nominee 1 of {count}.\nEnter Full Name:",
            "collect_nominee"
        )

    # ============================================================
    # STEP 7 — COLLECT NOMINEE DETAILS
    # ============================================================

    async def _step_collect_nominee(self, session, message):
        state = session.state or {}
        idx = state.get("idx", 0)
        total = state.get("nom_count", 1)
        data = state.get("nominees", [])

        # Ensure slot exists
        if idx >= len(data):
            data.append({})
        current = data[idx]

        # --------------------- 1. NAME ----------------------
        if "name" not in current:
            if len(message.strip()) < 2:
                return self._response(
                    "Please enter a valid name:",
                    "collect_nominee"
                )

            current["name"] = message.strip()
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"What is {current['name']}'s relationship?",
                "collect_nominee",
                quick=["Father", "Mother", "Spouse", "Child1", "Child2", "Sibling", "Other"]
            )

        # --------------------- 2. RELATIONSHIP ----------------------
        if "relationship" not in current:
            rel = message.strip()
            if not rel:
                return self._response("Please enter a valid relationship:", "collect_nominee")

            current["relationship"] = rel
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Enter DOB of {current['name']} (YYYY-MM-DD) or 'N/A':",
                "collect_nominee"
            )

        # --------------------- 3. DOB ----------------------
        if "dob" not in current:
            dob = message.strip()

            if dob.lower() in ["n/a", "na"]:
                value = None
            else:
                if not self._val_date(dob):
                    return self._response(
                        "Invalid date. Use YYYY-MM-DD or 'N/A':",
                        "collect_nominee"
                    )
                value = dob

            current["dob"] = value
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Enter Age of {current['name']} (or 'N/A'):",
                "collect_nominee"
            )

        # --------------------- 4. AGE ----------------------
        if "age" not in current:
            msg = message.strip()

            if msg.lower() in ["n/a", "na"]:
                value = None
            else:
                try:
                    val = int(msg)
                    if val < 0 or val > 120:
                        raise ValueError
                    value = val
                except:
                    return self._response(
                        "Age must be between 1–120 or 'N/A':",
                        "collect_nominee"
                    )

            current["age"] = value
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"What percentage should {current['name']} receive?",
                "collect_nominee"
            )

        # --------------------- 5. PROPORTION ----------------------
        if "proportion" not in current:
            try:
                pct = float(message.strip())
                if not (0 < pct <= 100):
                    raise ValueError
            except:
                return self._response(
                    "Please enter percentage between 1–100:",
                    "collect_nominee"
                )

            current["proportion"] = pct
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Enter Address of {current['name']} (must end with PIN):",
                "collect_nominee"
            )

        # --------------------- 6. ADDRESS ----------------------
        if "address" not in current:
            if not self._val_address(message):
                return self._response(
                    "Address must end with a 6-digit PIN.\nPlease re-enter:",
                    "collect_nominee"
                )

            current["address"] = message.strip()
            data[idx] = current
            state["nominees"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            # All nominees done?
            if idx == total - 1:
                return await self._finalize_nominees(session)

            # Prepare next
            state["idx"] = idx + 1
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Nominee {idx+1} saved.\nEnter name for Nominee {idx+2}:",
                "collect_nominee"
            )

        return self._response("Please continue entering details.", "collect_nominee")


    # ============================================================
    # NOMINEE FINALIZATION
    # ============================================================

    async def _finalize_nominees(self, session):
        """
        Validate nominee proportions = 100% and save nominees.
        """
        state = session.state or {}
        nominees = state.get("nominees", [])
        total_pct = sum(float(n.get("proportion", 0)) for n in nominees)

        # Must total 100%
        if abs(total_pct - 100) > 0.01:
            lines = [
                "Total percentage must be exactly 100%.",
                "Your current allocation:"
            ]
            for i, n in enumerate(nominees, 1):
                lines.append(f"{i}. {n['name']} — {n['proportion']}%")

            return self._response(
                "\n".join(lines) +
                "\n\nEnter corrected percentages (comma separated):\nExample: 60, 40",
                "collect_nominee"
            )

        # Clear old nominees
        await crud.delete_nominees(self.db, session.candidate_id)

        # Save new ones
        for n in nominees:
            obj = NomineeCreate(
                name=n["name"],
                relationship=n["relationship"],
                dob=n.get("dob"),
                age=n.get("age"),
                proportion=n["proportion"],
                address=n["address"]
            )
            await crud.create_nominee(self.db, session.candidate_id, obj)

        # Move to dependents
        await crud.update_session_step(self.db, session.session_id, "dependent_intro")

        return self._response(
            "Nominees saved successfully.\n"
            "How many dependents would you like to add? (0–5)",
            "dependent_intro"
        )

    # ============================================================
    # STEP 8 — DEPENDENT INTRO
    # ============================================================

    async def _step_dependent_intro(self, session, message):
        try:
            count = int(message.strip())
            if not (0 <= count <= 5):
                raise ValueError
        except:
            return self._response(
                "Please enter a number between 0 and 5:",
                "dependent_intro"
            )

        if count == 0:
            # Skip → final summary
            return await self._show_final_summary(session)

        # Initialize dependent flow
        state = {"dep_count": count, "idx": 0, "dependents": []}
        await crud.update_session_state(self.db, session.session_id, state)
        await crud.update_session_step(self.db, session.session_id, "collect_dependent")

        return self._response(
            f"Adding Dependent 1 of {count}.\nEnter Full Name:",
            "collect_dependent"
        )

    # ============================================================
    # STEP 9 — COLLECT DEPENDENT DETAILS
    # ============================================================

    async def _step_collect_dependent(self, session, message):
        state = session.state or {}
        idx = state.get("idx", 0)
        total = state.get("dep_count", 0)
        data = state.get("dependents", [])

        # Ensure slot exists
        if idx >= len(data):
            data.append({})
        current = data[idx]

        # --------------------- 1. NAME ----------------------
        if "name" not in current:
            if len(message.strip()) < 2:
                return self._response(
                    "Please enter a valid name:",
                    "collect_dependent"
                )

            current["name"] = message.strip()
            data[idx] = current
            state["dependents"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            # Relationship list
            quick = [
                "Spouse", "Child1", "Child2",
                "Father", "Mother",
                "Father-in-law", "Mother-in-law"
            ]

            return self._response(
                f"What is {current['name']}'s relationship?",
                "collect_dependent",
                quick=quick
            )

        # --------------------- 2. RELATIONSHIP ----------------------
        if "relationship" not in current:
            rel = message.strip()
            rel_norm = rel.lower().replace(" ", "-")

            valid = [
                "spouse", "child1", "child2",
                "father", "mother",
                "father-in-law", "mother-in-law"
            ]

            if rel_norm not in valid:
                return self._response(
                    "Invalid relationship. Please choose from the list:",
                    "collect_dependent",
                    quick=[r.replace("-", " ").title() for r in valid]
                )

            # Validate dependent rules
            rule = await crud.validate_dependent_rules(
                self.db, session.candidate_id, rel_norm
            )
            if not rule["valid"]:
                return self._response(
                    f"{rule['error']}\nPlease choose a different relationship:",
                    "collect_dependent"
                )

            current["relationship"] = rel
            data[idx] = current
            state["dependents"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Enter DOB of {current['name']} (YYYY-MM-DD) or 'N/A':",
                "collect_dependent"
            )

        # --------------------- 3. DOB ----------------------
        if "dob" not in current:
            msg = message.strip()

            if msg.lower() in ["n/a", "na"]:
                value = None
            else:
                if not self._val_date(msg):
                    return self._response(
                        "Invalid date. Use YYYY-MM-DD or 'N/A':",
                        "collect_dependent"
                    )
                value = msg

            current["dob"] = value
            data[idx] = current
            state["dependents"] = data
            await crud.update_session_state(self.db, session.session_id, state)

            # Next dependent or finish
            if idx == total - 1:
                return await self._finalize_dependents(session)

            state["idx"] = idx + 1
            await crud.update_session_state(self.db, session.session_id, state)

            return self._response(
                f"Dependent {idx+1} saved.\nEnter Full Name for Dependent {idx+2}:",
                "collect_dependent"
            )

        return self._response("Please continue entering details.", "collect_dependent")

    # ============================================================
    # FINALIZE DEPENDENTS
    # ============================================================

    async def _finalize_dependents(self, session):
        state = session.state or {}
        dependents = state.get("dependents", [])

        # Clear old data
        await crud.delete_dependents(self.db, session.candidate_id)

        # Save new dependents
        for d in dependents:
            obj = DependentCreate(
                name=d["name"],
                relationship=d["relationship"],
                dob=d.get("dob")
            )
            await crud.create_dependent(self.db, session.candidate_id, obj)

        return await self._show_final_summary(session)

    # ============================================================
    # FINAL SUMMARY (BEFORE SUBMISSION)
    # ============================================================

    async def _show_final_summary(self, session):
        """
        Display full onboarding summary (Personal + Bank + Nominees + Dependents)
        with a professional tone.
        """
        personal = await crud.get_personal_details(self.db, session.candidate_id)
        nominees = await crud.get_nominees(self.db, session.candidate_id)
        dependents = await crud.get_dependents(self.db, session.candidate_id)

        summary = []
        summary.append("FINAL CONFIRMATION")
        summary.append("=" * 60)
        summary.append("")

        # ----------------------------------------------------------
        # PERSONAL DETAILS
        # ----------------------------------------------------------
        summary.append("PERSONAL DETAILS")
        summary.append(f"Full Name: {personal.full_name_as_per_aadhar}")
        summary.append(f"Date of Birth: {personal.dob}")
        summary.append(f"Gender: {personal.gender}")
        summary.append(f"Aadhar Number: {personal.aadhar_no}")
        summary.append(f"PAN Number: {personal.pan_no}")
        summary.append(f"Father/Husband: {personal.father_or_husband_name}")
        summary.append(f"Marital Status: {personal.marital_status}")
        summary.append(f"Blood Group: {personal.blood_group}")
        summary.append(f"Emergency Contact: {personal.emergency_contact_no}")
        summary.append(f"T-Shirt Size: {personal.t_shirt_size}")
        summary.append(f"Permanent Address: {personal.address_permanent}")
        summary.append(f"Current Address: {personal.address_current}")
        summary.append(f"PF Account Number: {personal.pf_acc_no or 'N/A'}")
        summary.append(f"UAN: {personal.uan or 'N/A'}")
        summary.append(f"Previous Exit Date: {personal.date_of_exit_from_previous_company or 'N/A'}")
        summary.append("")

        # ----------------------------------------------------------
        # BANK DETAILS
        # ----------------------------------------------------------
        summary.append("BANK DETAILS")
        summary.append(f"Bank Account Number: {personal.bank_acc_no}")
        summary.append(f"IFSC Code: {personal.ifsc_code}")
        summary.append("")

        # ----------------------------------------------------------
        # NOMINEES
        # ----------------------------------------------------------
        summary.append("NOMINEE DETAILS")
        if nominees:
            for i, n in enumerate(nominees, 1):
                summary.append(
                    f"{i}. {n.name} ({n.relationship_type}) — {n.proportion}% "
                    f"| DOB: {n.dob or 'N/A'} | Age: {n.age or 'N/A'}"
                )
        else:
            summary.append("No nominees added.")
        summary.append("")

        # ----------------------------------------------------------
        # DEPENDENTS
        # ----------------------------------------------------------
        summary.append("DEPENDENT DETAILS")
        if dependents:
            for i, d in enumerate(dependents, 1):
                summary.append(
                    f"{i}. {d.name} ({d.relationship_type}) | DOB: {d.dob or 'N/A'}"
                )
        else:
            summary.append("No dependents added.")
        summary.append("")

        summary.append("=" * 60)
        summary.append("Is all the information correct?")

        await crud.update_session_step(self.db, session.session_id, "final_confirmation")

        return self._response(
            "\n".join(summary),
            "final_confirmation",
            quick=["Yes, Submit", "No, Need Changes"]
        )

    # ============================================================
    # FINAL CONFIRMATION (Handles Submit OR Edit)
    # ============================================================

    async def _step_final_confirmation(self, session, message):
        msg = message.lower().strip()

        # ------------------ USER SUBMITTED ------------------
        if msg in ["yes", "y", "yes, submit", "submit", "correct"]:
            await crud.complete_session(self.db, session.session_id)
            candidate = await crud.get_candidate(self.db, session.candidate_id)

            return self._response(
                f"Thank you {candidate.first_name}. Your onboarding has been completed successfully.\n\n"
                "All your details have been securely recorded.\n"
                "The HR team will review and contact you with next steps.\n\n"
                "You may now close this chat.",
                "completed"
            )

        # ------------------ USER WANTS TO EDIT ------------------
        if msg in ["no", "n", "need changes", "no, need changes", "edit", "change"]:
            await crud.update_session_step(self.db, session.session_id, "edit_section_intro")

            return self._response(
                "Which section would you like to edit?\n\n"
                "Options:\n"
                "• Personal Details\n"
                "• Bank Information\n"
                "• Nominees\n"
                "• Dependents\n\n"
                "Please type the section name:",
                "edit_section_intro"
            )

        # Unknown input → repeat question
        return self._response(
            "Please choose one of the options:\n"
            "Yes, Submit\n"
            "No, Need Changes",
            "final_confirmation",
            quick=["Yes, Submit", "No, Need Changes"]
        )



    # ============================================================
    # EDIT SELECT (Old Entry Point) – maps to new edit_intro step
    # ============================================================
    async def _step_edit_select(self, session, message):
        """
        Backward compatibility handler.
        Redirects to the correct edit section selector.
        """
        msg = message.lower().strip()

        # ---------------- PERSONAL ----------------
        if "personal" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_personal_show")
            return await self._edit_personal_show(session)

        # ---------------- BANK ----------------
        if "bank" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_bank_show")
            return await self._edit_bank_show(session)

        # ---------------- NOMINEE ----------------
        if "nominee" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_nominee_list")
            return await self._edit_nominee_list(session)

        # ---------------- DEPENDENT ----------------
        if "dependent" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_dependent_list")
            return await self._edit_dependent_list(session)

        # ---------------- INVALID ----------------
        return self._response(
            "Please specify one valid section to edit:\n"
            "Personal Details, Bank Information, Nominees, Dependents",
            "edit_select"
        )


    # ============================================================
    # STEP: EDIT SECTION INTRO (Decide which block user wants)
    # ============================================================

    async def _step_edit_section_intro(self, session, message):
        msg = message.lower().strip()

        # ---------------- PERSONAL ----------------
        if "personal" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_personal_show")
            return await self._edit_personal_show(session)

        # ---------------- BANK ----------------
        if "bank" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_bank_show")
            return await self._edit_bank_show(session)

        # ---------------- NOMINEES ----------------
        if "nominee" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_nominee_list")
            return await self._edit_nominee_list(session)

        # ---------------- DEPENDENTS ----------------
        if "dependent" in msg:
            await crud.update_session_step(self.db, session.session_id, "edit_dependent_list")
            return await self._edit_dependent_list(session)

        # ---------------- WRONG INPUT ----------------
        return self._response(
            "Please specify one valid section:\n"
            "Personal Details, Bank Information, Nominees, Dependents",
            "edit_section_intro"
        )

    # ============================================================
    # =====================  EDIT SECTION  ========================
    # ============================================================

    # ============================================================
    # PERSONAL DETAILS — SHOW BLOCK FOR EDITING
    # ============================================================

    async def _edit_personal_show(self, session):
        personal = await crud.get_personal_details(self.db, session.candidate_id)

        lines = [
            "EDIT PERSONAL DETAILS",
            "=" * 50,
            f"Full Name: {personal.full_name_as_per_aadhar}",
            f"DOB: {personal.dob}",
            f"Gender: {personal.gender}",
            f"Aadhar: {personal.aadhar_no}",
            f"PAN: {personal.pan_no}",
            f"Father/Husband: {personal.father_or_husband_name}",
            f"Marital Status: {personal.marital_status}",
            f"Blood Group: {personal.blood_group}",
            f"Emergency Contact: {personal.emergency_contact_no}",
            f"T-Shirt Size: {personal.t_shirt_size}",
            f"Permanent Address: {personal.address_permanent}",
            f"Current Address: {personal.address_current}",
            f"PF Account No: {personal.pf_acc_no or 'N/A'}",
            f"UAN: {personal.uan or 'N/A'}",
            f"Previous Exit Date: {personal.date_of_exit_from_previous_company or 'N/A'}",
            "",
            "Provide changes in the following format:",
            "dob: 1995-01-15, gender: Male, pan: ABCDE1234F"
        ]

        await crud.update_session_step(self.db, session.session_id, "edit_personal_update")

        return self._response("\n".join(lines), "edit_personal_update")

    # ============================================================
    # PERSONAL DETAILS — APPLY EDITS
    # ============================================================

    async def _step_edit_personal_update(self, session, message):
        updates = self._parse_field_updates(message)

        if not updates:
            return self._response(
                "Unable to understand the update.\n"
                "Use: dob: 1995-01-15, gender: Male",
                "edit_personal_update"
            )

        # Validation
        if "dob" in updates and not self._val_date(updates["dob"]):
            return self._response("DOB must be YYYY-MM-DD format.", "edit_personal_update")

        if "pan_no" in updates and not self._val_pan(updates["pan_no"]):
            return self._response("Invalid PAN format (ABCDE1234F).", "edit_personal_update")

        if "aadhar_no" in updates and not self._val_aadhar(updates["aadhar_no"]):
            return self._response("Aadhar must be 12 digits.", "edit_personal_update")

        try:
            await crud.upsert_personal_details(
                self.db,
                session.candidate_id,
                PersonalDetailsUpdate(**updates)
            )
        except:
            return self._response(
                "Error applying changes. Check values and try again.",
                "edit_personal_update"
            )

        return await self._show_final_summary(session)

    # ============================================================
    # BANK DETAILS — SHOW FOR EDITING
    # ============================================================

    async def _edit_bank_show(self, session):
        personal = await crud.get_personal_details(self.db, session.candidate_id)

        lines = [
            "EDIT BANK INFORMATION",
            "=" * 50,
            f"Bank Account Number: {personal.bank_acc_no}",
            f"IFSC Code: {personal.ifsc_code}",
            "",
            "Provide update in this format:",
            "bank_acc_no: 123456789, ifsc_code: SBIN0001111"
        ]

        await crud.update_session_step(self.db, session.session_id, "edit_bank_update")

        return self._response("\n".join(lines), "edit_bank_update")

    # ============================================================
    # BANK DETAILS — APPLY EDIT
    # ============================================================

    async def _step_edit_bank_update(self, session, message):
        try:
            parts = [p.strip() for p in message.split(",") if ":" in p]
            updates = {}

            for p in parts:
                key, value = [x.strip() for x in p.split(":", 1)]
                key = key.lower()

                if key in ["bank", "account", "bank_acc_no"]:
                    updates["bank_acc_no"] = value
                elif key in ["ifsc", "ifsc_code"]:
                    updates["ifsc_code"] = value
                else:
                    return self._response("Unknown field in bank update.", "edit_bank_update")

            # Validation
            if "bank_acc_no" in updates:
                clean = updates["bank_acc_no"].replace(" ", "")
                if not clean.isdigit() or not (9 <= len(clean) <= 18):
                    return self._response("Invalid bank account number.", "edit_bank_update")

            if "ifsc_code" in updates and not self._val_ifsc(updates["ifsc_code"]):
                return self._response("Invalid IFSC code.", "edit_bank_update")

            await crud.upsert_personal_details(
                self.db,
                session.candidate_id,
                PersonalDetailsUpdate(**updates)
            )

        except Exception:
            return self._response("Unable to process bank update.", "edit_bank_update")

        return await self._show_final_summary(session)

    # ============================================================
    # NOMINEES — SHOW LIST
    # ============================================================
    async def _edit_nominee_list(self, session):
        nominees = await crud.get_nominees(self.db, session.candidate_id)

        if not nominees:
            return self._response(
                "No nominees available to edit.",
                "final_confirmation"
            )

        # Build pretty formatted list
        lines = ["EDIT NOMINEES", "=" * 50, ""]
        index_map = {}

        for i, n in enumerate(nominees, start=1):
            index_map[str(i)] = n.nominee_id
            lines.append(
                f"{i}. {n.name} ({n.relationship_type}) — {n.proportion}% "
                f"| DOB: {n.dob or 'N/A'} | Age: {n.age or 'N/A'}"
            )

        lines.append("")
        lines.append("Enter the nominee number to edit (1–%d):" % len(nominees))

        # Store map
        session.state = {"nominee_index_map": index_map}
        await crud.update_session_state(self.db, session.session_id, session.state)

        await crud.update_session_step(self.db, session.session_id, "edit_nominee_select")

        return self._response("\n".join(lines), "edit_nominee_select")


    # ============================================================
    # NOMINEES — SELECT NOMINEE TO EDIT
    # ============================================================
    async def _step_edit_nominee_select(self, session, message):
        choice = message.strip()
        id_map = session.state.get("nominee_index_map", {})

        if choice not in id_map:
            return self._response(
                "Invalid selection. Please enter a number from the list:",
                "edit_nominee_select"
            )

        nom_id = id_map[choice]
        nominee = await crud.get_nominee_by_id(self.db, nom_id)

        session.state["edit_nominee_id"] = nom_id
        await crud.update_session_state(self.db, session.session_id, session.state)

        await crud.update_session_step(self.db, session.session_id, "edit_nominee_update")

        lines = [
            "EDITING NOMINEE",
            "=" * 50,
            f"Name: {nominee.name}",
            f"Relationship: {nominee.relationship_type}",
            f"DOB: {nominee.dob or 'N/A'}",
            f"Age: {nominee.age or 'N/A'}",
            f"Proportion: {nominee.proportion}",
            f"Address: {nominee.address}",
            "",
            "Enter updates in this format:",
            "name: John, relationship: Spouse, proportion: 50, dob: 2000-05-01"
        ]

        return self._response("\n".join(lines), "edit_nominee_update")

    # ============================================================
    # NOMINEES — APPLY EDIT
    # ============================================================
    async def _step_edit_nominee_update(self, session, message):
        nom_id = session.state.get("edit_nominee_id")
        nominee = await crud.get_nominee_by_id(self.db, nom_id)

        if not nominee:
            return self._response("Nominee not found.", "edit_nominee_list")

        updates = self._parse_kv(message)

        # Validate fields
        if "proportion" in updates:
            try:
                v = float(updates["proportion"])
                if not (0 < v <= 100):
                    raise ValueError
            except:
                return self._response("Proportion must be a number between 1–100.", "edit_nominee_update")

        if "dob" in updates and updates["dob"].lower() not in ["na", "n/a"]:
            if not self._val_date(updates["dob"]):
                return self._response("DOB must be YYYY-MM-DD or N/A.", "edit_nominee_update")

        # Apply update
        await crud.update_nominee(self.db, nom_id, updates)

        # After update → show full nominee list again
        return await self._edit_nominee_list(session)

    # ============================================================
    # DEPENDENTS — SHOW LIST FOR EDITING
    # ============================================================
    async def _edit_dependent_list(self, session):
        deps = await crud.get_dependents(self.db, session.candidate_id)

        if not deps:
            return self._response(
                "No dependents available to edit.",
                "final_confirmation"
            )

        lines = ["EDIT DEPENDENTS", "=" * 50, ""]
        index_map = {}

        for i, d in enumerate(deps, start=1):
            index_map[str(i)] = d.dependent_id
            lines.append(
                f"{i}. {d.name} ({d.relationship_type}) | DOB: {d.dob or 'N/A'}"
            )

        lines.append("")
        lines.append("Enter the dependent number to edit (1–%d):" % len(deps))

        # Store index mapping
        session.state = {"dependent_index_map": index_map}
        await crud.update_session_state(self.db, session.session_id, session.state)

        await crud.update_session_step(self.db, session.session_id, "edit_dependent_select")

        return self._response("\n".join(lines), "edit_dependent_select")


    # ============================================================
    # DEPENDENTS — SELECT DEPENDENT TO EDIT
    # ============================================================
    async def _step_edit_dependent_select(self, session, message):
        choice = message.strip()
        id_map = session.state.get("dependent_index_map", {})

        if choice not in id_map:
            return self._response(
                "Invalid selection. Please enter a number from the list:",
                "edit_dependent_select"
            )

        dep_id = id_map[choice]
        dep = await crud.get_dependent_by_id(self.db, dep_id)

        session.state["edit_dependent_id"] = dep_id
        await crud.update_session_state(self.db, session.session_id, session.state)

        await crud.update_session_step(self.db, session.session_id, "edit_dependent_update")

        lines = [
            "EDITING DEPENDENT",
            "=" * 50,
            f"Name: {dep.name}",
            f"Relationship: {dep.relationship_type}",
            f"DOB: {dep.dob or 'N/A'}",
            "",
            "Enter changes in this format:",
            "name: John, relationship: Father, dob: 2001-05-10"
        ]

        return self._response("\n".join(lines), "edit_dependent_update")


    # ============================================================
    # DEPENDENTS — APPLY EDIT
    # ============================================================
    async def _step_edit_dependent_update(self, session, message):
        dep_id = session.state.get("edit_dependent_id")
        dep = await crud.get_dependent_by_id(self.db, dep_id)

        if not dep:
            return self._response("Dependent not found.", "edit_dependent_list")

        updates = self._parse_kv(message)

        # Relationship validation
        allowed = [
            "Spouse", "Child1", "Child2",
            "Father", "Mother",
            "Father-in-law", "Mother-in-law"
        ]
        if "relationship" in updates:
            if updates["relationship"] not in allowed:
                return self._response(
                    "Invalid relationship. Allowed:\n" + ", ".join(allowed),
                    "edit_dependent_update"
                )

        # DOB validation
        if "dob" in updates and updates["dob"].lower() not in ["n/a", "na"]:
            if not self._val_date(updates["dob"]):
                return self._response(
                    "DOB must be YYYY-MM-DD or N/A.", 
                    "edit_dependent_update"
                )

        # Apply updates
        await crud.update_dependent(self.db, dep_id, updates)

        # After update → show list again
        return await self._edit_dependent_list(session)

    # ============================================================
    # SESSION COMPLETED HANDLER
    # ============================================================
    async def _step_completed(self, session, message):
        """
        Handles cases where the session is already completed.
        Prevents user from entering further data.
        """
        return self._response(
            "This onboarding session has already been completed.\n"
            "If you need to make any changes, please contact the HR team.",
            "completed"
        )

    # ============================================================
    # UNKNOWN / FALLBACK STEP HANDLER
    # ============================================================
    async def _step_unknown(self, session, message):
        """
        Fallback when step name is incorrect or missing.
        Prevents the chatbot from crashing on unexpected states.
        """
        return self._response(
            "I could not determine your last step.\n"
            "Please re-enter your previous response.",
            session.current_step
        )
