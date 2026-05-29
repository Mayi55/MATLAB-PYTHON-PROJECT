% =========================
% matrix/matrixPower.m
% =========================

function [result,summary] = matrixPower(A,p)

if floor(p) ~= p
    error('Power must be integer');
end

if p < 0
    error('Negative powers are not allowed');
end

[r,c] = size(A);

if r ~= c
    error('Matrix must be square');
end

result = A^p;

summary = ...
    ['Matrix raised to power ',num2str(p)];

end

