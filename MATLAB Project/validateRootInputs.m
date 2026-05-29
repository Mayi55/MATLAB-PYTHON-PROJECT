function [valid, msg] = validateRootInputs(app)
    valid  = false;
    msg    = '';
    method = app.MethodDropDown.Value;
if isempty(strtrim(app.EquationField.Value))
        msg = 'Equation cannot be empty.'; return;
end
if app.ToleranceField.Value <= 0
        msg = 'Tolerance must be greater than 0.'; return;
end
if app.MaxIterField.Value < 1
        msg = 'Max Iterations must be at least 1.'; return;
end
switch method
case 'Incremental Search'
if app.Input2Field.Value <= 0
                msg = 'Step size (dx) must be greater than 0.'; return;
end
case {'Bisection', 'False Position'}
if app.Input1Field.Value >= app.Input2Field.Value
                msg = 'xl must be less than xu.'; return;
end
% Warn but do NOT block — scout finds brackets automatically
try
                f = createFunctionHandle(app.EquationField.Value);
if f(app.Input1Field.Value) * f(app.Input2Field.Value) > 0
                    app.ErrorLabel.Text = 'Warning: f(xl) and f(xu) same sign. Scout scanning for brackets...';
end
catch
end
case 'Newton-Raphson'
% xi only — scout auto-builds range
case 'Secant'
if app.Input1Field.Value == app.Input2Field.Value
                msg = 'x(i-1) and x(i) must be different values.'; return;
end
end
    valid = true;
end                                                                  