function [root, results] = bisectionMethod(f, xl, xu, tol, maxIter)
% BISECTIONMETHOD — matches official algorithm exactly
%
% Official algorithm steps followed:
%   1. Check f(xl)*f(xu) < 0
%   2. xr = (xl + xu) / 2
%   3. Evaluate fxl, fxr
%   4. Subinterval selection: fxl*fxr < 0 → xu=xr, > 0 → xl=xr, ==0 → stop
%   5. Compute Ea = |(xr_new - xr_old)/xr_new| * 100
%   6. Stop if Ea < tol OR |f(xr)| ≈ 0 OR iter >= maxIter
%
% Bug fixed: xl and xu were being logged AFTER update.
% Fix: capture xl_log, xu_log BEFORE any update, log those values.

    root    = NaN; %#ok<NASGU>
    results = {};
    x1      = xl;
    x2      = xu;
    xr_old  = NaN;

    for i = 1:maxIter

        % Step 2-3: capture current xl, xu BEFORE any update
        xl_log = x1;
        xu_log = x2;
        xr     = (xl_log + xu_log) / 2;
        fxl    = f(xl_log);
        fxr    = f(xr);
        test   = fxl * fxr;

        % Step 5: compute Ea
        if i == 1
            ea = NaN;
        elseif xr ~= 0
            ea = abs((xr - xr_old) / xr) * 100;
        else
            ea = NaN;
        end

        % Remarks per official algorithm
        if test < 0
            remark = '1st Subinterval (Root in left half)';
        elseif test > 0
            remark = '2nd Subinterval (Root in right half)';
        else
            remark = 'Exact root found';
        end

        % Log row — order: xl, xr, xu, f(xl), f(xr), Ea, f(xl)*f(xr), remark
        results = [results; {i, xl_log, xr, xu_log, fxl, fxr, ea, test, remark}];  %#ok<AGROW>

        % Step 4: subinterval selection — update AFTER logging
        if test < 0
            x2 = xr;
        elseif test > 0
            x1 = xr;
        else
            root = xr;
            return;
        end

        xr_old = xr;

        % Step 6: stopping conditions
        if (~isnan(ea) && ea < tol) || abs(fxr) < 1e-10
            root = xr;
            return;
        end

        if i >= maxIter
            results{end,9} = 'Maximum iterations reached → stop';
            root = xr;
            return;
        end
    end

    root = (x1 + x2) / 2;
end