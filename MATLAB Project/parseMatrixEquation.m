function op = parseMatrixEquation(eqnStr)
% PARSEMATRIXEQUATION — parses equation string to operation name
% Supported:
%   A*X=B | AX=B | X=A^-1*B  → Solve Linear System
%   A+B                       → Matrix Addition
%   A-B                       → Matrix Subtraction
%   A*B | AB                  → Matrix Multiplication
%   det(A)                    → Determinant
%   inv(A) | A^-1             → Inverse
%   A^T | A'                  → Transpose
%   A^n (n=integer)           → Matrix Power

op = '';
cleaned = upper(strtrim(eqnStr));
cleaned = strrep(cleaned, ' ', '');

% Solve Linear System
if ismember(cleaned, {'A*X=B','AX=B','X=A^-1*B','X=INV(A)*B','AX=B'})
    op = 'Solve Linear System';
    return;
end

% Addition
if ismember(cleaned, {'A+B','X=A+B'})
    op = 'Matrix Addition';
    return;
end

% Subtraction
if ismember(cleaned, {'A-B','X=A-B'})
    op = 'Matrix Subtraction';
    return;
end

% Multiplication
if ismember(cleaned, {'A*B','AB','X=A*B','X=AB'})
    op = 'Matrix Multiplication';
    return;
end

% Determinant
if ismember(cleaned, {'DET(A)','|A|'})
    op = 'Determinant';
    return;
end

% Inverse
if ismember(cleaned, {'INV(A)','A^-1','A^(-1)'})
    op = 'Inverse';
    return;
end

% Transpose
if ismember(cleaned, {'A^T','TRANSPOSE(A)','A'''})
    op = 'Transpose';
    return;
end

% Matrix Power — A^n
if length(cleaned) > 2 && cleaned(1) == 'A' && cleaned(2) == '^'
    nStr = cleaned(3:end);
    n = str2double(nStr);
    if ~isnan(n) && n == floor(n)
        op = 'Matrix Power';
        return;
    end
end
end