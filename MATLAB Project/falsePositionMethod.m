function [root, results] = falsePositionMethod(f, xl, xu, tol, maxIter)
% FALSEPOSITIONMETHOD (REGULA FALSI) — matches official algorithm exactly
%
% Official algorithm steps followed:
%   1. Check f(xL)*f(xU) < 0
%   2. fL = f(xL), fU = f(xU)
%   3. xR = (xU*fL - xL*fU) / (fL - fU)
%   4. fR = f(xR)
%   5. If fL*fR < 0: xU=xR  |  If fL*fR > 0: xL=xR  |  If fR==0: stop
%   6. Ea = |(xR_new - xR_old)/xR_new| * 100
%   7. Stop if Ea < tol OR fR ≈ 0 OR iter >= maxIter
%
% Bug fixed: xL and xU were logged AFTER update showing wrong values.
% Fix: capture xL_log, xU_log BEFORE update, log those values.

    root    = NaN;
    results = {};
    x1      = xl;
    x2      = xu;
    xr_old  = NaN;
    xr      = NaN;

    for i = 1:maxIter

        % Capture BEFORE update
        xL_log = x1;
        xU_log = x2;

        fL = f(xL_log);
        fU = f(xU_log);

        if fL == fU, break; end

        % Step 3: False Position formula
        xr = (xU_log*fL - xL_log*fU) / (fL - fU);
        fR = f(xr);

        % Step 6: Ea
        if i == 1
            ea = NaN;
        elseif xr ~= 0
            ea = abs((xr - xr_old) / xr) * 100;
        else
            ea = NaN;
        end

        test = fL * fR;

        % Remarks per official algorithm
        if test < 0
            remark = 'Root in left subinterval → update xU = xR';
        elseif test > 0
            remark = 'Root in right subinterval → update xL = xR';
        else
            remark = 'Exact root found → STOP';
        end

        % Log pre-update values
        results = [results; {i, xL_log, xU_log, xr, fL, fU, fR, ea, test, remark}]; %#ok<AGROW>

        % Step 5: update AFTER logging
        if test < 0
            x2 = xr;
        elseif test > 0
            x1 = xr;
        else
            root = xr;
            return;
        end

        xr_old = xr;

        % Step 7: stopping conditions
        if (~isnan(ea) && ea < tol) || abs(fR) < 1e-10
            root = xr;
            return;
        end

        if i >= maxIter
            results{end,10} = 'Maximum iterations reached → stop';
            root = xr;
            return;
        end
    end

    if ~isnan(xr)
        root = xr;
    end
end