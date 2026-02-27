from django import forms
from django.contrib.auth.forms import AuthenticationForm


class RoleLoginForm(AuthenticationForm):
    role = forms.ChoiceField(
        choices=(
            ("student", "Student"),
            ("teacher", "Faculty"),
            ("admin", "Admin"),
            ("administrator", "Administrator"),
        ),
        required=True,
        widget=forms.HiddenInput(),
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        selected_role = self.cleaned_data.get("role")
        if selected_role and user.role != selected_role:
            raise forms.ValidationError(
                "Selected role does not match this account.",
                code="invalid_role",
            )
