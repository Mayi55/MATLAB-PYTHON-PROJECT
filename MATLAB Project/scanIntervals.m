function brackets = scanIntervals(f, xStart, xEnd, numSteps)
% SCANINTERVALS  Scans [xStart,xEnd] and returns all sub-brackets where sign changes occur.
    if nargin < 4
        numSteps = 1000;
    end

    x        = linspace(xStart, xEnd, numSteps);
    brackets = [];

    for i = 1:length(x) - 1
        try
            fxi  = f(x(i));
            fxi1 = f(x(i+1));
        catch
            continue;
        end

        if ~isfinite(fxi) || ~isfinite(fxi1)
            continue;
        end

        if fxi * fxi1 < 0
            brackets = [brackets; x(i), x(i+1)]; %#ok<AGROW>
        end
    end

end