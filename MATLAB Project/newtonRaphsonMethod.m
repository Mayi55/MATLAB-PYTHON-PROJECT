function [root, results] = newtonRaphsonMethod(f, x0, tol, maxIter)
% NEWTONRAPHSONMETHOD — matches official algorithm exactly
%
% Official algorithm steps followed:
%   1. xi = x0 (user input)
%   2. fxi = f(xi), fdxi = f'(xi)
%   3. xi+1 = xi - (fxi / fdxi)
%   4. Ea = |(xi+1 - xi) / xi+1| * 100  (NaN on iteration 1)
%   5. Stop if Ea < tol OR |f(xi)| ≈ 0 OR iter >= maxIter
%
% Bug fixed: iteration 1 was showing scout midpoint, not user's xi.
% Fix: log xi BEFORE computing xi+1. On iteration 1, xi = x0 exactly.
%
% Note: Scout passes midpoints as x0 for multi-root detection.
%   The table shows those midpoints as xi in row 1, which is correct
%   because that IS the starting point Newton used.
%   If user wants to see their own xi=0, the scout must pass x0=0.

    root    = NaN; 
    results = {};
    h       = 1e-6;
    x       = x0;    % exact starting point

    for i = 1:maxIter

        % Step 2: evaluate at CURRENT x — log this as xi
        fx  = f(x);
        dfx = (f(x+h) - f(x-h)) / (2*h);

        % Guard: division by zero
        if abs(dfx) < eps
            results = [results; {i, x, fx, dfx, NaN, NaN, 'Derivative zero → method fails (stop)'}]; %#ok<AGROW>
            break;
        end

        % Step 3: compute xi+1 AFTER capturing current state
        x_new = x - fx/dfx;

        % Step 4: Ea
        if i == 1
            ea = NaN;
        elseif x_new ~= 0
            ea = abs((x_new - x) / x_new) * 100;
        else
            ea = NaN;
        end

        % Remarks per official algorithm
        if abs(dfx) < eps
            remark = 'Derivative zero → method fails (stop)';
        elseif ~isnan(ea) && ea < tol
            remark = 'Converged to root';
        elseif abs(fx) < 1e-10
            remark = 'Exact or near-exact root found';
        elseif i >= maxIter
            remark = 'Maximum iterations reached → stop';
        else
            if isnan(ea)
                remark = 'Iterating...';
            else
                remark = sprintf('Ea = %.6f%%', ea);
            end
        end

        % Log xi (current x, BEFORE shift) and xi+1 (x_new)
        results = [results; {i, x, fx, dfx, x_new, ea, remark}]; %#ok<AGROW>

        % Step 5: stopping conditions
        if (~isnan(ea) && ea < tol) || abs(fx) < 1e-10
            root = x_new;
            return;
        end

        if i >= maxIter
            root = x_new;
            return;
        end

        % Step 6: update xi = xi+1 AFTER logging
        x = x_new;
    end

    if isnan(root), root = x; end
end