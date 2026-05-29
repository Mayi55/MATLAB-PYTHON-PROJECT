function [root, results] = secantMethod(f, x_prev, x_curr, tol, maxIter)
% SECANTMETHOD — matches official algorithm exactly
%
% Official algorithm steps followed:
%   1. x_prev = x(i-1), x_curr = x(i)
%   2. f_prev = f(x_prev), f_curr = f(x_curr)
%   3. x_next = x_curr - f_curr*(x_curr - x_prev)/(f_curr - f_prev)
%   4. Ea = |(x_next - x_curr)/x_next| * 100
%   5. Update: x_prev = x_curr, x_curr = x_next
%   6. Stop if Ea < tol OR |f(x_next)| ≈ 0 OR iter >= maxIter
%
% Bug fixed: x0/x1 were logged AFTER shift, showing next iteration values.
% Fix: capture x0_log, x1_log BEFORE shift, log those.

    root    = NaN;
    results = {};
    x0      = x_prev;    % x(i-1) — user input on iteration 1
    x1      = x_curr;    % x(i)   — user input on iteration 1

    for i = 1:maxIter

        f0 = f(x0);
        f1 = f(x1);

        % Guard: division by zero
        if f1 == f0
            results = [results; {i, x0, x1, NaN, f0, f1, NaN, NaN, 'Division by zero → stop method'}]; %#ok<AGROW>
            break;
        end

        % Step 3: Secant formula
        x2 = x1 - f1*(x1 - x0)/(f1 - f0);
        f2 = f(x2);

        % Step 4: Ea
        if i == 1
            ea = NaN;
        elseif x2 ~= 0
            ea = abs((x2 - x1)/x2) * 100;
        else
            ea = NaN;
        end

        % Remarks
        if ~isnan(ea) && ea < tol
            remark = 'Converged to root';
        elseif abs(f2) < 1e-10
            remark = 'Root found';
        elseif i >= maxIter
            remark = 'Maximum iterations reached → stop';
        else
            remark = 'Iterating...';
        end

        % Capture x0, x1, x2 BEFORE shift — log these values
        x0_log = x0;
        x1_log = x1;
        x2_log = x2;

        results = [results; {i, x0_log, x1_log, x2_log, f0, f1, f2, ea, remark}]; %#ok<AGROW>

        % Step 6: stopping conditions
        if (~isnan(ea) && ea < tol) || abs(f2) < 1e-10
            root = x2;
            return;
        end

        if i >= maxIter
            root = x2;
            return;
        end

        % Step 5: update AFTER logging
        x0 = x1;
        x1 = x2;
    end

    if isnan(root), root = x1; end
end