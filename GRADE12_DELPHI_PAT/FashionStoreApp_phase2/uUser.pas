unit uUser;

interface

type
  // TUser object - holds the details of whichever person is logged in
  TUser = class
  private
    fUserID: Integer;      // primary key from tblUsers
    fFullName: String;
    fEmail: String;
    fUserRole: String;     // 'Customer' or 'Admin'
  public
    constructor Create(iUserID: Integer; sFullName, sEmail, sUserRole: String);
    function GetUserID: Integer;
    function GetFullName: String;
    function GetEmail: String;
    function GetUserRole: String;
  end;

implementation

constructor TUser.Create(iUserID: Integer; sFullName, sEmail, sUserRole: String);
begin
  fUserID := iUserID;
  fFullName := sFullName;
  fEmail := sEmail;
  fUserRole := sUserRole;
end;

function TUser.GetUserID: Integer;
begin
  Result := fUserID;
end;

function TUser.GetFullName: String;
begin
  Result := fFullName;
end;

function TUser.GetEmail: String;
begin
  Result := fEmail;
end;

function TUser.GetUserRole: String;
begin
  Result := fUserRole;
end;

end.
