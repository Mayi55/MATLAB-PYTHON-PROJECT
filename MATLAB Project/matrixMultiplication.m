% =========================
% matrix/matrixMultiplication.m
% =========================

function [result,summary] = matrixMultiplication(A,B)

if size(A,2) ~= size(B,1)
    error('Matrix dimensions are incompatible');
end

result = A * B;

summary = ...
    'Matrix multiplication completed successfully';

end

