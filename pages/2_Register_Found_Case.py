import uuid
import json
import base64
import streamlit as st

from pages.helper.data_models import PublicSubmissions
from pages.helper import db_queries
from pages.helper.utils import image_obj_to_numpy, extract_face_mesh_landmarks
from pages.helper.streamlit_helpers import require_login

st.set_page_config(page_title="Register Found Case")


def image_to_base64(image):
    return base64.b64encode(image).decode("utf-8")


if "login_status" not in st.session_state:
    st.write("You don't have access to this page")

elif st.session_state["login_status"]:
    user = st.session_state.user

    st.title("Register Found Case")

    image_col, form_col = st.columns(2)
    image_obj = None
    save_flag = 0

    with image_col:
        image_obj = st.file_uploader("Upload Face Image", type=["jpg", "jpeg", "png"], key="found_case")

        if image_obj:
            unique_id = str(uuid.uuid4())
            uploaded_file_path = f"./resources/{unique_id}.jpg"
            with open(uploaded_file_path, "wb") as f:
                f.write(image_obj.read())

            with st.spinner("Extracting facial features..."):
                st.image(image_obj)
                image_numpy = image_obj_to_numpy(uploaded_file_path)
                face_mesh = extract_face_mesh_landmarks(image_numpy)

    if image_obj:
        with form_col.form(key="found_case_form"):
            location = st.text_input("Location Found")
            mobile = st.text_input("Contact Number", max_chars=10)
            email = st.text_input("Email (optional)")
            birth_marks = st.text_input("Distinctive Birth Marks (optional)")

            submit_bt = st.form_submit_button("Save Found Case")

            if submit_bt:
                if face_mesh is None:
                    st.error("Could not extract face mesh. Please try another image.")
                elif not mobile:
                    st.warning("Contact number is required.")
                else:
                    public_case = PublicSubmissions(
                        id=unique_id,
                        submitted_by=user,
                        face_mesh=json.dumps(face_mesh),
                        location=location,
                        mobile=mobile,
                        email=email,
                        status="NF",  # Not Found
                        birth_marks=birth_marks,
                    )

                    db_queries.new_public_case(public_case)
                    save_flag = 1

        if save_flag:
            st.success("✅ Found case registered successfully!")

else:
    st.write("You don't have access to this page")
